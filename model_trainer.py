import os
import json
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'loan_model.pkl')
SCALER_PATH = os.path.join(BASE_DIR, 'scaler.pkl')
META_PATH = os.path.join(BASE_DIR, 'model_meta.json')

FEATURE_COLUMNS = [
    'age', 'income', 'loan_amount', 'loan_term', 'credit_score',
    'employment_status', 'dti_ratio', 'dependents', 'property_area', 'previous_default'
]

EMPLOYMENT_MAP = {'Unemployed': 0, 'Student': 1, 'Self-Employed': 2, 'Employed': 3}
PROPERTY_MAP = {'Rural': 0, 'Semiurban': 1, 'Urban': 2}

def generate_synthetic_data(num_samples=1500, random_seed=42):
    """Generates realistic banking dataset for training the ML model."""
    np.random.seed(random_seed)
    
    age = np.random.randint(18, 70, size=num_samples)
    income = np.random.uniform(15000, 250000, size=num_samples)
    loan_amount = np.random.uniform(2000, 150000, size=num_samples)
    loan_term = np.random.choice([12, 24, 36, 48, 60, 120, 180, 240, 360], size=num_samples)
    credit_score = np.random.randint(300, 850, size=num_samples)
    employment_status = np.random.choice([0, 1, 2, 3], size=num_samples, p=[0.05, 0.10, 0.25, 0.60])
    dti_ratio = np.random.uniform(0.05, 0.65, size=num_samples)
    dependents = np.random.choice([0, 1, 2, 3, 4], size=num_samples, p=[0.4, 0.25, 0.20, 0.10, 0.05])
    property_area = np.random.choice([0, 1, 2], size=num_samples, p=[0.3, 0.4, 0.3])
    previous_default = np.random.choice([0, 1], size=num_samples, p=[0.82, 0.18])

    # Rule-based ground truth with financial domain principles + controlled noise
    scores = (
        ((credit_score - 300) / 550.0) * 0.35 +
        ((0.65 - dti_ratio) / 0.60) * 0.25 +
        (np.clip(income / np.maximum(loan_amount * 0.8, 1.0), 0, 2.0) / 2.0) * 0.20 +
        (employment_status / 3.0) * 0.10 -
        (previous_default * 0.40) -
        (dependents * 0.02)
    )
    
    # Add gaussian noise
    noise = np.random.normal(0, 0.08, size=num_samples)
    final_score = scores + noise
    
    # Label: 1 for Approved, 0 for Rejected
    loan_status = (final_score >= 0.40).astype(int)

    df = pd.DataFrame({
        'age': age,
        'income': income,
        'loan_amount': loan_amount,
        'loan_term': loan_term,
        'credit_score': credit_score,
        'employment_status': employment_status,
        'dti_ratio': dti_ratio,
        'dependents': dependents,
        'property_area': property_area,
        'previous_default': previous_default,
        'loan_status': loan_status
    })
    return df

def train_and_save_model():
    """Trains the Machine Learning model, evaluates performance, and saves model artifacts."""
    print("Generating training dataset...")
    df = generate_synthetic_data(num_samples=1800)

    X = df[FEATURE_COLUMNS]
    y = df['loan_status']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Train Random Forest Classifier
    rf_model = RandomForestClassifier(n_estimators=120, max_depth=12, min_samples_split=4, random_state=42)
    rf_model.fit(X_train_scaled, y_train)

    # Evaluate
    y_pred = rf_model.predict(X_test_scaled)
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred).tolist()

    # Feature importances
    importances = rf_model.feature_importances_
    feat_imp = sorted(zip(FEATURE_COLUMNS, importances.tolist()), key=lambda x: x[1], reverse=True)

    # Save artifacts
    joblib.dump(rf_model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)

    metadata = {
        'accuracy': round(float(acc), 4),
        'precision': round(float(prec), 4),
        'recall': round(float(rec), 4),
        'f1_score': round(float(f1), 4),
        'confusion_matrix': cm,
        'feature_importances': [{'feature': f, 'importance': round(imp, 4)} for f, imp in feat_imp],
        'total_samples': len(df),
        'train_samples': len(X_train),
        'test_samples': len(X_test),
        'algorithm': 'Random Forest Classifier (120 Trees, Max Depth 12)'
    }

    with open(META_PATH, 'w') as f:
        json.dump(metadata, f, indent=2)

    print(f"Model successfully trained & saved!")
    print(f"Accuracy: {acc*100:.2f}% | Precision: {prec*100:.2f}% | Recall: {rec*100:.2f}% | F1: {f1*100:.2f}%")
    return metadata

if __name__ == '__main__':
    train_and_save_model()
