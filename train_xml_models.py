import cv2
import os
import numpy as np
from PIL import Image

# 1. Configuration
DATASET_DIR = "dataset"
MODELS_DIR = "models"
FACE_MODEL_PATH = os.path.join(MODELS_DIR, "face_model.xml")
IRIS_MODEL_PATH = os.path.join(MODELS_DIR, "iris_model.xml")

def get_images_and_labels(path):
    """
    Load images and labels from the specified dataset path.
    Each folder represents a separate class (identity).
    """
    image_paths = []
    for root, dirs, files in os.walk(path):
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                image_paths.append(os.path.join(root, file))

    face_samples = []
    ids = []
    
    # Create mapping for class names to integer labels
    class_names = sorted(next(os.walk(path))[1])
    label_map = {name: i for i, name in enumerate(class_names)}
    
    print(f"Loading data from {path}...")
    print(f"Found {len(class_names)} classes: {label_map}")

    for image_path in image_paths:
        # Load image and convert to grayscale
        PIL_img = Image.open(image_path).convert('L')
        img_numpy = np.array(PIL_img, 'uint8')
        
        # Get label from top-level folder relative to the search path
        # Example: path="dataset/iris", image_path="dataset/iris/iris_images/iris1_8/left/img.jpg"
        # We want the folder directly under "dataset/iris"
        relative_path = os.path.relpath(image_path, path)
        label_name = relative_path.split(os.sep)[0]
        
        if label_name not in label_map:
            print(f"Warning: Unexpected folder {label_name} found during execution. Skipping.")
            continue
            
        label_id = label_map[label_name]
        
        face_samples.append(img_numpy)
        ids.append(label_id)
        
    return face_samples, ids, label_map

def train_and_save(dataset_path, model_save_path, model_type):
    """
    Train LBPH recognizer and save as XML.
    """
    print(f"\n--- Training {model_type} Model ---")
    
    if not os.path.exists(dataset_path):
        print(f"Error: Dataset path {dataset_path} does not exist.")
        return

    faces, ids, label_map = get_images_and_labels(dataset_path)
    
    if not faces:
        print(f"Error: No images found for {model_type} training.")
        return

    # Create LBPH Face Recognizer
    # Note: Requires opencv-contrib-python
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    
    print(f"Training {model_type} recognizer...")
    recognizer.train(faces, np.array(ids))
    
    # Ensure models directory exists
    os.makedirs(MODELS_DIR, exist_ok=True)
    
    # Save the model
    recognizer.write(model_save_path)
    print(f"Model saved successfully to {model_save_path}")
    
    # Save class names for reference
    classes_file = model_save_path.replace(".xml", "_classes.txt")
    with open(classes_file, "w") as f:
        for name in sorted(label_map, key=label_map.get):
            f.write(f"{name}\n")
    print(f"Class names saved to {classes_file}")

if __name__ == "__main__":
    # Train for Face
    train_and_save(os.path.join(DATASET_DIR, "face"), FACE_MODEL_PATH, "Face")
    
    # Train for Iris
    train_and_save(os.path.join(DATASET_DIR, "iris"), IRIS_MODEL_PATH, "Iris")

    print("\n--- Training Complete ---")
