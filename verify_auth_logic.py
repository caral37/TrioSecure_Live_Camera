
import sys
import os

# Add the project directory to sys.path
project_dir = r"c:\Users\asus\Downloads\TrioSecure_Live_Camera"
sys.path.append(project_dir)

from llm_explain import generate_explanation

def verify_logic():
    score = 0.79
    threshold = 0.75
    
    print(f"Testing with Score: {score}")
    print(f"Threshold: {threshold}")
    
    access_granted = score > threshold
    print(f"Access Granted: {access_granted}")
    
    explanation = generate_explanation(score)
    print(f"Explanation: {explanation}")
    
    if access_granted and "POSITIVE MATCH" in explanation:
        print("\nSUCCESS: Logic is consistent.")
    else:
        print("\nFAILURE: Logic is inconsistent.")

if __name__ == "__main__":
    verify_logic()
