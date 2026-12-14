import sys
import os
import cv2
import numpy as np

# Add the project directory to sys.path
project_dir = r"e:\TrioSecure_Live_Camera"
sys.path.append(project_dir)

from src.auth.manager import AuthManager

def test_72_percent_match():
    print("--- Testing 72% Match Scenario ---")
    auth = AuthManager()
    
    # We want to mock a result where match_score is 0.72
    # The threshold is now 0.70, so it should pass IF anomaly is False.
    
    # Let's create a mock verifier result to simulate what happens inside authenticate_user
    # but since authenticate_user calls self.verifier.verify, we might need to mock that.
    
    # For a quicker test, let's just test the components.
    
    print(f"AuthManager Threshold: {auth.verifier.threshold}")
    
    # Test Stage 3: Anomaly Detection in llm_explain
    from llm_explain import validate_security_integrity
    score = 0.72
    username = "TestUser"
    report_raw = validate_security_integrity(score, username)
    print(f"Anomaly Report for {score}: {report_raw}")
    
    import json
    report = json.loads(report_raw)
    
    is_anomaly = report.get('is_anomaly', True)
    
    if score >= auth.verifier.threshold and not is_anomaly:
        print("\n[SUCCESS] 72% score would now GRANT access.")
    else:
        print("\n[FAILURE] 72% score still DENIED access.")
        print(f"Reason: score={score}, threshold={auth.verifier.threshold}, is_anomaly={is_anomaly}")

if __name__ == "__main__":
    test_72_percent_match()
