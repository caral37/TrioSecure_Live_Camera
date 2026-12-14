import sqlite3
import pickle
import os
from db_config import DB_CONFIG

DB_PATH = DB_CONFIG['database']

def get_db_connection():
    return sqlite3.connect(DB_PATH)

def save_user(username, data, email=None):
    """
    Saves a registered user to the unified biometric_system table.
    Initializes match_score, auth_result, etc. to default values.
    """
    conn = get_db_connection()
    c = conn.cursor()
    try:
        blob = pickle.dumps(data)
        # We handle conflicts in app.py logic, but keep integrity here
        c.execute('''
            INSERT INTO biometric_system (username, encoded_template, email, auth_result) 
            VALUES (?, ?, ?, 'REGISTERED') 
            ON CONFLICT(username) DO UPDATE SET 
                encoded_template=excluded.encoded_template, 
                email=excluded.email
        ''', (username, blob, email))
        conn.commit()
        return True
    except sqlite3.IntegrityError as e:
        print(f"Duplication Error: {e}")
        return False
    except sqlite3.Error as err:
        print(f"Error saving user: {err}")
        return False
    finally:
        c.close()
        conn.close()

def check_user_exists(username=None, email=None):
    """
    Checks if a username or email already exists in the database.
    Returns (exists, field_name)
    """
    conn = get_db_connection()
    c = conn.cursor()
    try:
        if username:
            c.execute('SELECT 1 FROM biometric_system WHERE username=?', (username,))
            if c.fetchone():
                return True, "username"
        if email:
            c.execute('SELECT 1 FROM biometric_system WHERE email=?', (email,))
            if c.fetchone():
                return True, "email"
        return False, None
    finally:
        c.close()
        conn.close()

def get_user(username):
    """
    Retrieves a user's biometric template for comparison.
    """
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute('SELECT encoded_template, email FROM biometric_system WHERE username=? AND encoded_template IS NOT NULL', (username,))
        row = c.fetchone()
        if row:
            return {
                'data': pickle.loads(row[0]),
                'email': row[1]
            }
        return None
    except sqlite3.Error as err:
        print(f"Error getting user: {err}")
        return None
    finally:
        c.close()
        conn.close()

def get_all_users():
    """
    Retrieves all registered user templates.
    """
    conn = get_db_connection()
    c = conn.cursor()
    try:
        # Only get rows that have templates (registered users)
        c.execute('SELECT username, encoded_template, email FROM biometric_system WHERE encoded_template IS NOT NULL')
        rows = c.fetchall()
        users = {}
        for row in rows:
            users[row[0]] = {
                'data': pickle.loads(row[1]),
                'email': row[2]
            }
        return users
    except sqlite3.Error as err:
        print(f"Error getting all users: {err}")
        return {}
    finally:
        c.close()
        conn.close()

def log_auth_attempt(username, match_score, auth_result, anomaly_score, explanation_text, security_flags):
    """
    Updates the biometric_system table with the result of an authentication attempt.
    """
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute('''
            INSERT INTO biometric_system (username, match_score, auth_result, anomaly_score, explanation_text, security_flags) 
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(username) DO UPDATE SET 
                match_score=excluded.match_score, 
                auth_result=excluded.auth_result, 
                anomaly_score=excluded.anomaly_score, 
                explanation_text=excluded.explanation_text, 
                security_flags=excluded.security_flags
        ''', (username, match_score, auth_result, anomaly_score, explanation_text, security_flags))
        conn.commit()
    except sqlite3.Error as err:
        print(f"Error logging auth attempt: {err}")
    finally:
        c.close()
        conn.close()
