import cv2
import sys
import os
import numpy as np
from encode import encode_image
from match import detailed_similarity_score

def match_faces(image_path_1, image_path_2):
    """
    Extracts features from two face images and compares them.
    """
    print(f"--- TrioSecure Feature Matcher ---")
    
    # 1. Extract features from first image
    print(f"Processing Image 1: {image_path_1}...")
    features_1 = encode_image(image_path_1)
    if features_1 is None:
        print(f"Error: Could not extract features from {image_path_1}. Ensure a face and eyes are clearly visible.")
        return

    # 2. Extract features from second image
    print(f"Processing Image 2: {image_path_2}...")
    features_2 = encode_image(image_path_2)
    if features_2 is None:
        print(f"Error: Could not extract features from {image_path_2}. Ensure a face and eyes are clearly visible.")
        return

    # 3. Compare features
    print("\nComparing Biometric Signatures...")
    results = detailed_similarity_score(features_1, features_2)
    
    # 4. Display results
    print("-" * 40)
    print(f"Face Similarity:     {results['face_score']:.4f}")
    print(f"Iris Similarity:     {results['iris_score']:.4f}")
    print(f"Combined Confidence: {results['combined_score']:.4f}")
    print("-" * 40)
    
    threshold = 0.70
    if results['combined_score'] > threshold:
        print("RESULT: IDENTITY MATCH CONFIRMED")
    else:
        print("RESULT: IDENTITY MISMATCH")
    print("-" * 40)

if __name__ == "__main__":
    # Use default images if no arguments provided
    img1 = "register.jpg"
    img2 = "login.jpg"
    
    if len(sys.argv) > 2:
        img1 = sys.argv[1]
        img2 = sys.argv[2]
    
    if not os.path.exists(img1) or not os.path.exists(img2):
        print(f"Usage: python feature_matcher.py <image1_path> <image2_path>")
        print(f"Example: python feature_matcher.py register.jpg login.jpg")
        
        if not os.path.exists(img1): print(f"File not found: {img1}")
        if not os.path.exists(img2): print(f"File not found: {img2}")
        sys.exit(1)
        
    match_faces(img1, img2)
