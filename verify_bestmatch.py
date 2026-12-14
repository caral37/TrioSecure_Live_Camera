import torch
import json
import os
import sys

# Add current directory to path
sys.path.append(os.getcwd())

from models import build_mobilenet_model

def verify_bestmatch():
    print("--- Verifying bestmatch.pt ---")
    
    if not os.path.exists('bestmatch.pt'):
        print("FAILED: bestmatch.pt not found")
        return
        
    if not os.path.exists('bestmatch_classes.json'):
        print("FAILED: bestmatch_classes.json not found")
        return

    try:
        with open('bestmatch_classes.json', 'r') as f:
            classes = json.load(f)
        
        print(f"Loading bestmatch.pt with {len(classes)} classes: {classes}")
        
        model = build_mobilenet_model(num_classes=len(classes), pretrained=False)
        model.load_state_dict(torch.load('bestmatch.pt', weights_only=True))
        model.eval()
        
        print("SUCCESS: Loaded bestmatch.pt successfully.")
        
        if os.path.exists('bestmatch_metadata.json'):
            with open('bestmatch_metadata.json', 'r') as f:
                meta = json.load(f)
            print(f"Metadata identified arch: {meta.get('arch')}")
            print(f"Best Val Loss: {meta.get('best_val_loss')}")
            
    except Exception as e:
        print(f"FAILED: Error during verification: {e}")

if __name__ == "__main__":
    verify_bestmatch()
