import os
import json
import numpy as np
import joblib
from flask import Flask, render_template, request, jsonify

from model_trainer import (
    train_and_save_model, MODEL_PATH, SCALER_PATH, META_PATH,
    FEATURE_COLUMNS, EMPLOYMENT_MAP, PROPERTY_MAP
)
from database import (
    init_db, insert_application, get_all_applications,
    delete_application, get_analytics_summary
)

app = Flask(__name__)

# Ensure DB and Model are initialized
init_db()
if not os.path.exists(MODEL_PATH) or not os.path.exists(SCALER_PATH):
    print("Model file not found. Auto-training Machine Learning model...")
    train_and_save_model()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No input data provided'}), 400

        applicant_name = data.get('applicant_name', 'Anonymous Applicant').strip() or 'Anonymous Applicant'
        age = int(data.get('age', 30))
        income = float(data.get('income', 50000))
        loan_amount = float(data.get('loan_amount', 20000))
        loan_term = int(data.get('loan_term', 36))
        credit_score = int(data.get('credit_score', 650))
        emp_str = data.get('employment_status', 'Employed')
        dti_ratio = float(data.get('dti_ratio', 0.30))
        dependents = int(data.get('dependents', 0))
        prop_str = data.get('property_area', 'Urban')
        prev_default = int(data.get('previous_default', 0))

        # Encoding categorical variables
        emp_code = EMPLOYMENT_MAP.get(emp_str, 3)
        prop_code = PROPERTY_MAP.get(prop_str, 2)

        # Feature vector
        feature_vector = np.array([[
            age, income, loan_amount, loan_term, credit_score,
            emp_code, dti_ratio, dependents, prop_code, prev_default
        ]])

        # Load ML model & scaler
        rf_model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)

        scaled_features = scaler.transform(feature_vector)
        prediction = rf_model.predict(scaled_features)[0]
        probabilities = rf_model.predict_proba(scaled_features)[0]

        approval_probability = round(float(probabilities[1]) * 100, 2)
        prediction_result = 'Approved' if prediction == 1 else 'Rejected'

        # Risk Classification
        if approval_probability >= 75:
            risk_level = 'Low Risk'
        elif approval_probability >= 45:
            risk_level = 'Medium Risk'
        else:
            risk_level = 'High Risk'

        # Detailed Factor Analysis Breakdown
        factors = []
        if credit_score >= 740:
            factors.append({'type': 'positive', 'title': 'Excellent Credit Score', 'desc': f'Credit score of {credit_score} demonstrates high reliability.'})
        elif credit_score >= 650:
            factors.append({'type': 'positive', 'title': 'Fair Credit Score', 'desc': f'Credit score of {credit_score} meets baseline standards.'})
        else:
            factors.append({'type': 'negative', 'title': 'Low Credit Score', 'desc': f'Credit score of {credit_score} increases default vulnerability.'})

        if dti_ratio <= 0.30:
            factors.append({'type': 'positive', 'title': 'Optimal Debt-to-Income (DTI)', 'desc': f'DTI ratio of {int(dti_ratio*100)}% reflects healthy debt capacity.'})
        elif dti_ratio <= 0.45:
            factors.append({'type': 'neutral', 'title': 'Moderate DTI Ratio', 'desc': f'DTI ratio of {int(dti_ratio*100)}% is within manageable limits.'})
        else:
            factors.append({'type': 'negative', 'title': 'High DTI Ratio', 'desc': f'DTI ratio of {int(dti_ratio*100)}% indicates financial stress.'})

        income_to_loan = income / max(loan_amount, 1.0)
        if income_to_loan >= 2.0:
            factors.append({'type': 'positive', 'title': 'Strong Income Adequacy', 'desc': f'Annual income (${income:,.0f}) comfortably covers requested loan (${loan_amount:,.0f}).'})
        elif income_to_loan >= 1.0:
            factors.append({'type': 'neutral', 'title': 'Adequate Income', 'desc': f'Income is sufficient for loan repayment.'})
        else:
            factors.append({'type': 'negative', 'title': 'Insufficient Income Buffer', 'desc': f'Loan amount (${loan_amount:,.0f}) is high relative to annual income (${income:,.0f}).'})

        if prev_default == 1:
            factors.append({'type': 'negative', 'title': 'Previous Loan Default Record', 'desc': 'Historical default significantly lowers approval score.'})
        else:
            factors.append({'type': 'positive', 'title': 'Clean Repayment History', 'desc': 'No previous loan default history detected.'})

        # DB Insertion
        db_payload = {
            'applicant_name': applicant_name,
            'age': age,
            'income': income,
            'loan_amount': loan_amount,
            'loan_term': loan_term,
            'credit_score': credit_score,
            'employment_status': emp_str,
            'dti_ratio': dti_ratio,
            'dependents': dependents,
            'property_area': prop_str,
            'previous_default': prev_default,
            'prediction_result': prediction_result,
            'approval_probability': approval_probability,
            'risk_level': risk_level
        }
        app_id = insert_application(db_payload)

        return jsonify({
            'success': True,
            'id': app_id,
            'applicant_name': applicant_name,
            'prediction_result': prediction_result,
            'approval_probability': approval_probability,
            'risk_level': risk_level,
            'key_factors': factors
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/applications', methods=['GET'])
def list_applications():
    search = request.args.get('search', '').strip()
    status = request.args.get('status', 'All').strip()
    limit = int(request.args.get('limit', 100))
    offset = int(request.args.get('offset', 0))
    
    result = get_all_applications(search=search, status=status, limit=limit, offset=offset)
    return jsonify(result)

@app.route('/api/applications/<int:app_id>', methods=['DELETE'])
def remove_application(app_id):
    success = delete_application(app_id)
    if success:
        return jsonify({'message': f'Application #{app_id} deleted successfully.'})
    return jsonify({'error': 'Application not found.'}), 404

@app.route('/api/analytics', methods=['GET'])
def analytics():
    summary = get_analytics_summary()
    return jsonify(summary)

@app.route('/api/model-info', methods=['GET'])
def model_info():
    if os.path.exists(META_PATH):
        with open(META_PATH, 'r') as f:
            meta = json.load(f)
        return jsonify(meta)
    return jsonify({'error': 'Model metadata not available.'}), 444

@app.route('/api/retrain', methods=['POST'])
def retrain():
    try:
        metadata = train_and_save_model()
        return jsonify({'success': True, 'message': 'Model retrained successfully!', 'metadata': metadata})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting AI Loan Approval Prediction System Web Server...")
    app.run(host='0.0.0.0', port=5000, debug=True)
