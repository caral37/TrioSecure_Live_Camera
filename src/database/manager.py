import sqlite3
import pickle
import os
import sys

# Ensure src is in path for relative imports if run as script
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from db_config import DB_CONFIG
from src.security.crypto_utils import encrypt_data, decrypt_data

DB_PATH = DB_CONFIG['database']

def get_db_connection():
    return sqlite3.connect(DB_PATH)

def initialize_database():
    """Ensures basic biometric schema."""
    conn = get_db_connection()
    c = conn.cursor()
    # Simple table: username (PK), template (blob), email (text), auth_result (text), score (real)
    c.execute('''
        CREATE TABLE IF NOT EXISTS biometric_system (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            encoded_template BLOB,
            email TEXT,
            auth_result TEXT,
            match_score REAL,
            explanation_text TEXT,
            last_login TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_user(username, data, email=None):
    """Saves user with encrypted biometric templates."""
    conn = get_db_connection()
    c = conn.cursor()
    try:
        # Pickle then Encrypt
        raw_blob = pickle.dumps(data)
        encrypted_blob = encrypt_data(raw_blob)
        
        c.execute('''
            INSERT INTO biometric_system (username, encoded_template, email, auth_result) 
            VALUES (?, ?, ?, 'REGISTERED') 
            ON CONFLICT(username) DO UPDATE SET 
                encoded_template=excluded.encoded_template, 
                email=excluded.email
        ''', (username, encrypted_blob, email))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error saving user: {e}")
        return False
    finally:
        conn.close()

def get_user(username):
    """Retrieves and decrypts user template."""
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute('SELECT encoded_template, email FROM biometric_system WHERE username=?', (username,))
        row = c.fetchone()
        if row and row[0]:
            decrypted_blob = decrypt_data(row[0])
            return {
                'data': pickle.loads(decrypted_blob),
                'email': row[1]
            }
        return None
    except Exception as e:
        print(f"Error getting user: {e}")
        return None
    finally:
        conn.close()

def get_all_users():
    """Retrieves all users with decrypted templates."""
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute('SELECT username, encoded_template, email FROM biometric_system WHERE encoded_template IS NOT NULL')
        rows = c.fetchall()
        users = {}
        for row in rows:
            try:
                decrypted_blob = decrypt_data(row[1])
                users[row[0]] = {
                    'data': pickle.loads(decrypted_blob),
                    'email': row[2]
                }
            except:
                continue # Skip if decryption fails (e.g. old unencrypted data)
        return users
    finally:
        conn.close()

def log_auth_attempt(username, match_score, auth_result, explanation_text):
    """Updates authentication outcome."""
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute('''
            INSERT INTO biometric_system (username, match_score, auth_result, explanation_text, last_login) 
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(username) DO UPDATE SET 
                match_score=excluded.match_score, 
                auth_result=excluded.auth_result, 
                explanation_text=excluded.explanation_text,
                last_login=excluded.last_login
        ''', (username, match_score, auth_result, explanation_text))
        conn.commit()
    except Exception as e:
        print(f"Error logging attempt: {e}")
    finally:
        conn.close()
