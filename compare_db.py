import sys
import os
import time
import numpy as np
from database import get_all_users
from match import detailed_similarity_score
from encode import encode_image

def compare_with_database(image_path=None):
    """
    Captures or loads an image, encodes it, and compares it with all users in the database.
    """
    print("\n" + "="*60)
    print("--- TrioSecure Database Template Comparison ---")
    print("="*60)

    # 1. Get image to compare
    if not image_path:
        image_path = "login.jpg" # Default to login.jpg if exists
        if not os.path.exists(image_path):
             print("Please provide an image path or ensure login.jpg exists.")
             return
             
    print(f"Target Image: {image_path}")
    
    # 2. Encode image
    print("Encoding target biometric features...")
    live_features = encode_image(image_path)
    
    if live_features is None:
        print("ERROR: Could not extract biometric features from target image.")
        return

    # 3. Retrieve all users from database
    print("Retrieving templates from database...")
    db_users = get_all_users()
    
    if not db_users:
        print("INFO: No users found in the database.")
        return

    print(f"Found {len(db_users)} registered users.")
    print("-" * 60)
    print(f"{'Username':<15} | {'Face':<10} | {'Iris':<10} | {'Combined':<10} | {'Result'}")
    print("-" * 60)

    best_match = None
    best_score = -1.0
    threshold = 0.70

    # 4. Compare with each user
    for username, user_info in db_users.items():
        db_template = user_info['data']
        
        try:
            results = detailed_similarity_score(live_features, db_template)
            
            face_score = results['face_score']
            iris_score = results['iris_score']
            combined_score = results['combined_score']
            
            status = "MATCH" if combined_score >= threshold else "MISMATCH"
            
            print(f"{username:<15} | {face_score:<10.4f} | {iris_score:<10.4f} | {combined_score:<10.4f} | {status}")
            
            if combined_score > best_score:
                best_score = combined_score
                best_match = username
                
        except Exception as e:
            print(f"Error matching with {username}: {e}")

    print("-" * 60)
    if best_match and best_score >= threshold:
        print(f"\nFINAL RESULT: IDENTITY CONFIRMED as '{best_match}'")
        print(f"Confidence: {best_score*100:.2f}%")
    else:
        print("\nFINAL RESULT: IDENTITY NOT VERIFIED")
        if best_match:
            print(f"Closest Match: '{best_match}' ({best_score*100:.2f}%)")
    print("="*60 + "\n")

if __name__ == "__main__":
    img_path = sys.argv[1] if len(sys.argv) > 1 else None
    compare_with_database(img_path)
