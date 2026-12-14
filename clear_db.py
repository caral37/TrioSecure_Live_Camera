import sqlite3
import os
from db_config import DB_CONFIG

def clear_database():
    db_path = DB_CONFIG['database']
    if not os.path.exists(db_path):
        print(f"Error: Database file not found at {db_path}")
        return

    print(f"Connecting to database at {db_path}...")
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Get count before deletion
        cursor.execute("SELECT COUNT(*) FROM biometric_system")
        count = cursor.fetchone()[0]
        print(f"Current record count: {count}")

        if count == 0:
            print("Database is already empty.")
            return

        # Perform deletion
        print("Deleting all records from 'biometric_system' table...")
        cursor.execute("DELETE FROM biometric_system")
        conn.commit()
        
        # Reset autoincrement
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='biometric_system'")
        conn.commit()

        print(f"Successfully deleted {count} records and reset IDs.")

    except sqlite3.Error as err:
        print(f"Database error: {err}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    confirm = input("Are you sure you want to delete ALL data in the database? (y/n): ").strip().lower()
    if confirm == 'y':
        clear_database()
    else:
        print("Operation cancelled.")
