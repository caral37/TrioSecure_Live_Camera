
import numpy as np
from match import similarity_score

def test_weighting():
    # Mock inputs
    # Face match score = 1.0 (identical vectors)
    # Iris match score = 0.0 (orthogonal vectors)
    
    # Create dummy vectors
    vec_a = np.array([1, 0, 0], dtype=np.float32)
    vec_b_face = np.array([1, 0, 0], dtype=np.float32) # Perfect match for face
    vec_b_iris = np.array([0, 1, 0], dtype=np.float32) # No match for iris
    
    input_a = {'face': vec_a, 'iris': vec_a}
    input_b = {'face': vec_b_face, 'iris': vec_b_iris}
    
    # Expected score: (1.0 * 0.5) + (0.0 * 0.5) = 0.5
    score = similarity_score(input_a, input_b)
    
    print(f"Face Score: 1.0, Iris Score: 0.0")
    print(f"Combined Score: {score}")
    
    if abs(score - 0.5) < 0.0001:
        print("SUCCESS: Weighting is 50/50 (Face/Iris)")
    else:
        print(f"FAILURE: Expected 0.5, got {score}")

if __name__ == "__main__":
    test_weighting()
