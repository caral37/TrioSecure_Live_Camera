import sqlite3
import os

DB_PATH = "biometric_db.sqlite"

def analyze_logs():
    if not os.path.exists(DB_PATH):
        print(f"Error: {DB_PATH} not found.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT username, score, status, risk_level, explanation FROM auth_logs ORDER BY timestamp DESC LIMIT 20")
        rows = cursor.fetchall()
        
        print(f"{'Username':<15} | {'Score':<6} | {'Status':<12} | {'Risk':<8}")
        print("-" * 50)
        for row in rows:
            print(f"{str(row[0]):<15} | {row[1]:<6.4f} | {row[2]:<12} | {row[3]:<8}")
            # print(f"Explanation: {row[4][:50]}...")
            
    except sqlite3.OperationalError as e:
        print(f"Database error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    analyze_logs()
