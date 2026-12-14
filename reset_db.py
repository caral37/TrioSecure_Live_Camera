import os
import sys

# Ensure src in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

try:
    from src.database.manager import initialize_database, DB_PATH
    
    print(f"Target Database: {DB_PATH}")
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print("Existing database removed.")
    
    initialize_database()
    print("New simplified database schema initialized successfully.")
    
except Exception as e:
    print(f"Error resetting database: {e}")
