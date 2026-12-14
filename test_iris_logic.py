import cv2
import numpy as np
import os
from encode import encode_image
from match import similarity_score

def create_dummy_face_image():
    # Create a dummy image that will trigger face and eye detection
    # This is tricky without a real face. 
    # Validating with specific logic might be better.
    # Instead, let's unit test the logic with mocked cv2 if possible, or just rely on the structure.
    # actually, I can't easily mock cv2 here.
    # I will just test the match logic with dictionary inputs.
    pass

def test_match_logic():
    print("Testing Match Logic...")
    
    # Create dummy embeddings
    # Face Match (Identical vectors)
    face_a = np.zeros(100, dtype=np.float32)
    face_a[0] = 1.0 
    face_b = face_a.copy()
    
    # Iris Mismatch (Orthogonal vectors)
    iris_a = np.zeros(100, dtype=np.float32)
    iris_a[0] = 1.0
    iris_b = np.zeros(100, dtype=np.float32)
    iris_b[1] = 1.0
    
    enc_a = {'face': face_a, 'iris': iris_a}
    enc_b = {'face': face_b, 'iris': iris_b}
    
    score = similarity_score(enc_a, enc_b)
    
    # Expected: 0.5 * 1.0 (face) + 0.5 * 0.0 (iris) = 0.5
    print(f"Score (Face Match, Iris Mismatch): {score}")
    
    if 0.45 < score < 0.55:
        print("PASS: Weighted score is 50/50 (Face/Iris).")
    else:
        print("FAIL: Weighted score unexpected.")

if __name__ == "__main__":
    test_match_logic()
