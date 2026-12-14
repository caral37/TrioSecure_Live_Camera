
import sys
import os

# Add the project directory to sys.path
project_dir = r"c:\Users\asus\Downloads\TrioSecure_Live_Camera"
sys.path.append(project_dir)

from llm_explain import generate_explanation

def test_llm_logic():
    print("Testing LLM Logic (Offline Simulation)...")
    
    # Force Offline Mode
    if "OPENAI_API_KEY" in os.environ:
        del os.environ["OPENAI_API_KEY"]
    
    score = 0.82
    print(f"\n[Test] Generating 5 explanations for score {score} (Expected: >75% Positive Context)")
    
    # Store results to check for variety
    outputs = set()
    
    for i in range(5):
        explanation = generate_explanation(score)
        print(f"Run {i+1}: {explanation}")
        outputs.add(explanation)
        
    print("\n--- Verification ---")
    if len(outputs) > 1:
        print("SUCCESS: System generated varied responses (Simulated AI works).")
    else:
        print("WARNING: System generated identical responses (Check randomization).")
        
    # Check content of one response to ensure it's not the old static string
    sample = list(outputs)[0]
    if "Biometric data indicates" not in sample: # Old static string part
         print("SUCCESS: Response format is new/dynamic.")

if __name__ == "__main__":
    test_llm_logic()
