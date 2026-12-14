import numpy as np

def calculate_cosine(a, b):
    # Ensure shapes are identical for dot product
    if a.shape != b.shape:
        return 0.0
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    score = np.dot(a, b) / (norm_a * norm_b)
    # Clamp to [-1, 1] to avoid float precision issues beyond range
    return float(np.clip(score, -1.0, 1.0))

def similarity_score(a, b):
    # Handle dictionary input (Face + Iris)
    if isinstance(a, dict) and isinstance(b, dict):
        # Face Score
        face_a = np.array(a.get('face', [])).astype(np.float32)
        face_b = np.array(b.get('face', [])).astype(np.float32)
        score_face = calculate_cosine(face_a, face_b)
        
        # Iris Score
        iris_a = np.array(a.get('iris', [])).astype(np.float32)
        iris_b = np.array(b.get('iris', [])).astype(np.float32)
        score_iris = calculate_cosine(iris_a, iris_b)
        
        # Weighted Score: 50% Face, 50% Iris (Fallback to 100% Face if iris missing)
        if iris_a is None or iris_b is None or len(iris_a) == 0 or len(iris_b) == 0:
            final_score = score_face
        else:
            final_score = (score_face * 0.5) + (score_iris * 0.5)
        return float(final_score)
    
    # Handle legacy input (just arrays)
    a_arr = np.array(a).astype(np.float32)
    b_arr = np.array(b).astype(np.float32)
    return calculate_cosine(a_arr, b_arr)

def detailed_similarity_score(a, b):
    # Handle dictionary input (Face + Iris)
    if isinstance(a, dict) and isinstance(b, dict):
        # Face Score
        face_a = np.array(a.get('face', [])).astype(np.float32)
        face_b = np.array(b.get('face', [])).astype(np.float32)
        score_face = calculate_cosine(face_a, face_b)
        
        # Iris Score
        iris_a = np.array(a.get('iris', [])).astype(np.float32)
        iris_b = np.array(b.get('iris', [])).astype(np.float32)
        score_iris = calculate_cosine(iris_a, iris_b)
        
        # Weighted Score: 50% Face, 50% Iris (Fallback to 100% Face if iris missing)
        if iris_a is None or iris_b is None or len(iris_a) == 0 or len(iris_b) == 0:
            final_score = score_face
            score_iris = 0.0
        else:
            final_score = (score_face * 0.5) + (score_iris * 0.5)
        
        return {
            "face_score": float(score_face),
            "iris_score": float(score_iris),
            "combined_score": float(final_score)
        }
        
    # Handle legacy input (just arrays)
    a_arr = np.array(a).astype(np.float32)
    b_arr = np.array(b).astype(np.float32)
    score = calculate_cosine(a_arr, b_arr)
    return {
        "face_score": float(score),
        "iris_score": 0.0,
        "combined_score": float(score)
    }
