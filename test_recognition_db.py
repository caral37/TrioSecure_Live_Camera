import cv2
import torch
import numpy as np
import os
import time
from database import get_all_users
from match import detailed_similarity_score
from encode import encode_image, face_extractor, iris_extractor, get_dl_embedding
from liveness import is_live

# Configuration
CONFIDENCE_THRESHOLD = 0.70
MODELS_DIR = "models"

def run_db_recognition():
    """
    Real-time recognition using database templates.
    """
    print("\n" + "="*60)
    print("--- TrioSecure Database-backed Real-time Recognition ---")
    print("="*60)
    
    # 1. Load users from database
    print("Loading templates from database...")
    db_users = get_all_users()
    if not db_users:
        print("ERROR: No registered users found in database.")
        return

    print(f"Active Identities: {list(db_users.keys())}")
    print("Press 'q' to quit")
    
    # 2. Setup Haar Cascades for fast detection prior to encoding
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    
    # 3. Initialize Webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Could not open webcam.")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            display_frame = frame.copy()
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces for initial localization
            faces = face_cascade.detectMultiScale(gray, 1.3, 5, minSize=(100, 100))
            
            for (x, y, w, h) in faces:
                # To keep it fast, we only encode and match if we have a stable face
                # For real-time, we might want to skip frames or only process largest face
                
                # Draw box
                cv2.rectangle(display_frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                
                # --- This is the key part: Encode current frame ---
                # We reuse the logic from encode.py but on the frame directly
                # However, encode_image usually takes a path. 
                # Let's adapt it or use internal functions.
                
                # For simplicity in this script, we'll use a temporary file or a specialized function
                # Actually, encode.py could be slightly updated to take a numpy array
                
                # Let's use a temporary file for now to leverage the full pipeline in encode.py
                temp_path = "temp_capture.jpg"
                cv2.imwrite(temp_path, frame)
                
                # Encode (this includes liveness, alignment, and feature extraction)
                features = encode_image(temp_path)
                
                if features:
                    best_match = "Unknown"
                    max_score = 0.0
                    
                    # Compare with DB
                    for name, info in db_users.items():
                        score_data = detailed_similarity_score(features, info['data'])
                        combined = score_data['combined_score']
                        
                        if combined > max_score:
                            max_score = combined
                            best_match = name
                    
                    # Display Results
                    color = (0, 255, 0) if max_score >= CONFIDENCE_THRESHOLD else (0, 0, 255)
                    label = f"{best_match} ({max_score*100:.1f}%)"
                    
                    cv2.putText(display_frame, label, (x, y-10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                    
                    if max_score >= CONFIDENCE_THRESHOLD:
                        cv2.putText(display_frame, "IDENTITY VERIFIED", (x, y+h+25),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                else:
                    cv2.putText(display_frame, "Scanning...", (x, y-10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)

            cv2.imshow('TrioSecure - DB Template Recognition', display_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()
        if os.path.exists("temp_capture.jpg"):
            os.remove("temp_capture.jpg")

if __name__ == "__main__":
    run_db_recognition()
