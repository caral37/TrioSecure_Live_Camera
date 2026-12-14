import cv2
import numpy as np
from encode import encode_image
from match import detailed_similarity_score

def debug_mismatch():
    reg_path = "register.jpg"
    log_path = "login.jpg"
    
    print(f"DEBUG: Encoding {reg_path}...")
    enc_reg = encode_image(reg_path)
    if enc_reg is None:
        print("Failed to encode register.jpg")
        return
    
    print(f"Register Face Embedding Stats: Mean={np.mean(enc_reg['face']):.4f}, Std={np.std(enc_reg['face']):.4f}, Norm={np.linalg.norm(enc_reg['face']):.4f}")
    print(f"Register Face Sample: {enc_reg['face'][:5]}")
    print(f"Register Iris Embedding Stats: Mean={np.mean(enc_reg['iris']):.4f}, Std={np.std(enc_reg['iris']):.4f}, Norm={np.linalg.norm(enc_reg['iris']):.4f}")

    print(f"DEBUG: Encoding {log_path}...")
    enc_log = encode_image(log_path)
    if enc_log is None:
        print("Failed to encode login.jpg")
        return

    print(f"Login Face Embedding Stats: Mean={np.mean(enc_log['face']):.4f}, Std={np.std(enc_log['face']):.4f}, Norm={np.linalg.norm(enc_log['face']):.4f}")
    print(f"Login Face Sample: {enc_log['face'][:5]}")
    print(f"Login Iris Embedding Stats: Mean={np.mean(enc_log['iris']):.4f}, Std={np.std(enc_log['iris']):.4f}, Norm={np.linalg.norm(enc_log['iris']):.4f}")

    print("\n--- Matching Results ---")
    results = detailed_similarity_score(enc_log, enc_reg)
    print(f"Face Similarity: {results['face_score']:.4f}")
    print(f"Iris Similarity: {results['iris_score']:.4f}")
    print(f"Combined Score:  {results['combined_score']:.4f}")

if __name__ == "__main__":
    debug_mismatch()
