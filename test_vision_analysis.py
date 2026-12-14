import os
import sys
import json
from llm_explain import analyze_biometric_image

def test_vision():
    print("\n" + "="*60)
    print("=== LLM Vision Analysis Test ===")
    print("="*60)
    
    # Check for API Key
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("[WARNING] OPENAI_API_KEY not found in environment.")
        print("Falling back to mock mode if implemented, or erroring.")
        
    test_images = ["register.jpg", "login.jpg"]
    
    for img_path in test_images:
        if not os.path.exists(img_path):
            print(f"[SKIP] {img_path} not found.")
            continue
            
        print(f"\n[ANALYZING] {img_path}...")
        result = analyze_biometric_image(img_path)
        
        print(f"Result for {img_path}:")
        print(json.dumps(result, indent=4))
        
        if result.get("is_spoof"):
            print(f"ALERT: Spoof detected in {img_path}: {result.get('reason')}")
        else:
            print(f"SUCCESS: {img_path} looks like a legitimate biometric capture.")

    print("\n" + "="*60)

if __name__ == "__main__":
    test_vision()
