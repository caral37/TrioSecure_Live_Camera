import sqlite3
import numpy as np
import io
import cv2
from encode import encode_image
from match import similarity_score

def adapt_array(arr):
    out = io.BytesIO()
    np.save(out, arr)
    out.seek(0)
    return sqlite3.Binary(out.read())

def convert_array(text):
    out = io.BytesIO(text)
    out.seek(0)
    return np.load(out)

# Register adapters (copied from what I assume database.py does, will verify when I read it)
sqlite3.register_adapter(np.ndarray, adapt_array)
sqlite3.register_converter("array", convert_array)

def check_db_match():
    # 1. Encode register.jpg
    print("Encoding register.jpg...")
    encoded_local = encode_image('register.jpg')
    if encoded_local is None:
        print("Failed to encode register.jpg")
        return

    print(f"Local encoding shape: {encoded_local.shape}")
    print(f"Local encoding sample: {encoded_local[:10]}")

    # 2. Fetch from DB
    print("\nFetching users from DB...")
    conn = sqlite3.connect('biometric_db.sqlite', detect_types=sqlite3.PARSE_DECLTYPES)
    c = conn.cursor()
    c.execute("SELECT username, encoding FROM users")
    users = c.fetchall()
    conn.close()

    print(f"Found {len(users)} users.")

    for username, encoding in users:
        print(f"\nUser: {username}")
        print(f"DB encoding shape: {encoding.shape}")
        print(f"DB encoding sample: {encoding[:10]}")
        
        score = similarity_score(encoded_local, encoding)
        print(f"Similarity Score: {score}")

if __name__ == "__main__":
    check_db_match()
