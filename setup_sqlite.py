import sqlite3
import os
from db_config import DB_CONFIG

def setup_database():
    db_path = DB_CONFIG['database']
    print(f"Initializing SQLite database at {db_path}...")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        print("Creating unified table 'biometric_system'...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS biometric_system (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                encoded_template BLOB,
                match_score REAL DEFAULT 0.0,
                anomaly_score TEXT DEFAULT 'UNKNOWN',
                auth_result TEXT DEFAULT 'NOT_ATTEMPTED',
                explanation_text TEXT,
                security_flags TEXT,
                email TEXT UNIQUE,
                last_login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        
        print("Database setup completed successfully.")

    except sqlite3.Error as err:
        print(f"Error setting up SQLite: {err}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    setup_database()
