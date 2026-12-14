import sqlite3
import os

db_path = r'e:\TrioSecure_Live_Camera\biometric_db.sqlite'

if not os.path.exists(db_path):
    print(f"Database not found at {db_path}")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # List tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print(f"Tables: {tables}")
    
    for table_info in tables:
        table_name = table_info[0]
        print(f"\n--- Table: {table_name} ---")
        cursor.execute(f"SELECT * FROM {table_name} LIMIT 10")
        rows = cursor.fetchall()
        for row in rows:
            print(row)
            
        # Check for duplicates based on name or email if applicable
        if table_name.lower() in ['users', 'user']:
            cursor.execute(f"SELECT name, email, COUNT(*) FROM {table_name} GROUP BY name, email HAVING COUNT(*) > 1")
            dupes = cursor.fetchall()
            if dupes:
                print(f"Found duplicates in {table_name}: {dupes}")
            else:
                print(f"No duplicates found in {table_name} based on name and email.")
                
    conn.close()
