import os
import json
import torch
import shutil
from models import build_mobilenet_model, BasicCNN

MODELS_DIR = "models"
TARGET_MODEL = "bestmatch.pt"
TARGET_CLASSES = "bestmatch_classes.json"
TARGET_METADATA = "bestmatch_metadata.json"

def consolidate_best_model():
    print("--- Consolidating Best Model ---")
    
    metadata_files = [f for f in os.listdir(MODELS_DIR) if f.endswith("_metadata.json") and "face" in f]
    
    if not metadata_files:
        print("Error: No face model metadata found in models/ directory.")
        return False
        
    best_metadata = None
    best_loss = float('inf')
    best_file = None
    
    for meta_file in metadata_files:
        path = os.path.join(MODELS_DIR, meta_file)
        with open(path, 'r') as f:
            data = json.load(f)
            
        # We prefer models with more classes, then lower validation loss
        # If best_val_loss is 0 (like in some of yours), we look at epochs_trained
        loss = data.get('best_val_loss', 999)
        num_classes = data.get('num_classes', 0)
        
        print(f"Checking {meta_file}: Classes={num_classes}, Loss={loss}")
        
        if best_metadata is None or num_classes > best_metadata.get('num_classes', 0):
            best_metadata = data
            best_loss = loss
            best_file = meta_file
        elif num_classes == best_metadata.get('num_classes', 0) and loss < best_loss:
            best_metadata = data
            best_loss = loss
            best_file = meta_file

    if not best_file:
        print("Error: Could not determine best model.")
        return False

    # FIX: Correctly map metadata to actual model files
    # face_metadata.json (3 classes) -> face_model.pth
    # face_mobilenet_metadata.json (1 class) -> face_mobilenet_model.pth
    
    num_classes = best_metadata.get('num_classes', 0)
    if num_classes == 3:
        model_name = "face_model.pth"
        classes_name = "face_model_classes.txt" # This matches the XML/LBPH pattern but we want JSON if possible
        classes_json = "face_classes.json" # Fallback/Primary JSON
    else:
        model_name = best_file.replace("_metadata.json", "_model.pth")
        classes_json = best_file.replace("_metadata.json", "_classes.json")

    model_path = os.path.join(MODELS_DIR, model_name)
    if not os.path.exists(model_path):
        # Last resort fallback
        model_path = os.path.join(MODELS_DIR, "face_model.pth")

    if not os.path.exists(model_path):
        print(f"Error: Model file {model_path} not found.")
        return False

    print(f"\nBest Model Identified: {model_name} (from {best_file})")
    
    # Copy model to root
    print(f"Saving model from {model_path} to {TARGET_MODEL}...")
    shutil.copy2(model_path, TARGET_MODEL)
    
    # Save classes from metadata directly to ensure mismatch doesn't happen
    classes_list = best_metadata.get('classes', [])
    print(f"Saving {len(classes_list)} classes from metadata to {TARGET_CLASSES}...")
    with open(TARGET_CLASSES, 'w') as f:
        json.dump(classes_list, f, indent=2)
    
    # Save metadata
    print(f"Saving metadata to {TARGET_METADATA}...")
    with open(TARGET_METADATA, 'w') as f:
        json.dump(best_metadata, f, indent=2)

    print("\n[SUCCESS] bestmatch.pt and associated files created in root directory.")
    return True

if __name__ == "__main__":
    consolidate_best_model()
