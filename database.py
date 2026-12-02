import sqlite3
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'loan_approval.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            applicant_name TEXT NOT NULL,
            age INTEGER NOT NULL,
            income REAL NOT NULL,
            loan_amount REAL NOT NULL,
            loan_term INTEGER NOT NULL,
            credit_score INTEGER NOT NULL,
            employment_status TEXT NOT NULL,
            dti_ratio REAL NOT NULL,
            dependents INTEGER NOT NULL,
            property_area TEXT NOT NULL,
            previous_default INTEGER NOT NULL,
            prediction_result TEXT NOT NULL,
            approval_probability REAL NOT NULL,
            risk_level TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    
    # Check if empty, seed default data
    cursor.execute('SELECT COUNT(*) FROM applications')
    count = cursor.fetchone()[0]
    if count == 0:
        seed_sample_data(cursor)
        conn.commit()
        
    conn.close()

def seed_sample_data(cursor):
    sample_records = [
        ('Rahul Sharma', 34, 120000.0, 35000.0, 36, 750, 'Employed', 0.22, 1, 'Urban', 0, 'Approved', 94.5, 'Low Risk'),
        ('Priya Patel', 28, 45000.0, 25000.0, 60, 610, 'Self-Employed', 0.48, 2, 'Semiurban', 0, 'Rejected', 38.2, 'High Risk'),
        ('Amit Verma', 45, 180000.0, 60000.0, 120, 810, 'Employed', 0.15, 0, 'Urban', 0, 'Approved', 98.1, 'Low Risk'),
        ('Sneha Reddy', 26, 32000.0, 15000.0, 24, 580, 'Unemployed', 0.55, 0, 'Rural', 1, 'Rejected', 14.3, 'High Risk'),
        ('Vikram Singh', 41, 95000.0, 40000.0, 48, 690, 'Employed', 0.31, 2, 'Semiurban', 0, 'Approved', 82.4, 'Low Risk'),
        ('Ananya Nair', 31, 68000.0, 30000.0, 36, 640, 'Self-Employed', 0.38, 1, 'Urban', 0, 'Approved', 68.7, 'Medium Risk'),
        ('Karan Malhotra', 52, 140000.0, 80000.0, 180, 720, 'Employed', 0.28, 3, 'Urban', 0, 'Approved', 89.0, 'Low Risk'),
        ('Deepak Kumar', 23, 28000.0, 12000.0, 12, 520, 'Student', 0.62, 0, 'Rural', 1, 'Rejected', 18.5, 'High Risk'),
        ('Kavita Rao', 38, 85000.0, 45000.0, 60, 660, 'Self-Employed', 0.35, 1, 'Semiurban', 0, 'Approved', 73.2, 'Medium Risk'),
        ('Siddharth Mehta', 49, 210000.0, 50000.0, 24, 830, 'Employed', 0.12, 2, 'Urban', 0, 'Approved', 99.2, 'Low Risk')
    ]
    cursor.executemany('''
        INSERT INTO applications (
            applicant_name, age, income, loan_amount, loan_term, credit_score,
            employment_status, dti_ratio, dependents, property_area, previous_default,
            prediction_result, approval_probability, risk_level
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', sample_records)

def insert_application(data):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO applications (
            applicant_name, age, income, loan_amount, loan_term, credit_score,
            employment_status, dti_ratio, dependents, property_area, previous_default,
            prediction_result, approval_probability, risk_level
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['applicant_name'], data['age'], data['income'], data['loan_amount'],
        data['loan_term'], data['credit_score'], data['employment_status'],
        data['dti_ratio'], data['dependents'], data['property_area'],
        data['previous_default'], data['prediction_result'],
        data['approval_probability'], data['risk_level']
    ))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id

def get_all_applications(search=None, status=None, limit=100, offset=0):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = 'SELECT * FROM applications WHERE 1=1'
    params = []
    
    if search:
        query += ' AND (applicant_name LIKE ? OR property_area LIKE ? OR employment_status LIKE ?)'
        wildcard = f'%{search}%'
        params.extend([wildcard, wildcard, wildcard])
        
    if status and status != 'All':
        query += ' AND prediction_result = ?'
        params.append(status)
        
    query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?'
    params.extend([limit, offset])
    
    cursor.execute(query, params)
    rows = [dict(row) for row in cursor.fetchall()]
    
    # Also get total count
    count_query = 'SELECT COUNT(*) FROM applications WHERE 1=1'
    count_params = []
    if search:
        count_query += ' AND (applicant_name LIKE ? OR property_area LIKE ? OR employment_status LIKE ?)'
        count_params.extend([wildcard, wildcard, wildcard])
    if status and status != 'All':
        count_query += ' AND prediction_result = ?'
        count_params.append(status)
        
    cursor.execute(count_query, count_params)
    total = cursor.fetchone()[0]
    
    conn.close()
    return {'records': rows, 'total': total}

def delete_application(app_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM applications WHERE id = ?', (app_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted

def get_analytics_summary():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM applications')
    total_apps = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM applications WHERE prediction_result = 'Approved'")
    approved_apps = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM applications WHERE prediction_result = 'Rejected'")
    rejected_apps = cursor.fetchone()[0]
    
    cursor.execute('SELECT AVG(income), AVG(loan_amount), AVG(credit_score) FROM applications')
    avg_income, avg_loan, avg_credit = cursor.fetchone()
    
    cursor.execute('SELECT risk_level, COUNT(*) FROM applications GROUP BY risk_level')
    risk_counts = {row[0]: row[1] for row in cursor.fetchall()}
    
    cursor.execute('SELECT property_area, COUNT(*) FROM applications GROUP BY property_area')
    area_counts = {row[0]: row[1] for row in cursor.fetchall()}
    
    cursor.execute('SELECT employment_status, COUNT(*) FROM applications GROUP BY employment_status')
    emp_counts = {row[0]: row[1] for row in cursor.fetchall()}
    
    conn.close()
    
    approval_rate = round((approved_apps / total_apps * 100), 1) if total_apps > 0 else 0.0
    
    return {
        'total_applications': total_apps,
        'approved_applications': approved_apps,
        'rejected_applications': rejected_apps,
        'approval_rate': approval_rate,
        'avg_income': round(avg_income or 0, 2),
        'avg_loan_amount': round(avg_loan or 0, 2),
        'avg_credit_score': round(avg_credit or 0, 1),
        'risk_distribution': risk_counts,
        'property_area_distribution': area_counts,
        'employment_distribution': emp_counts
    }
