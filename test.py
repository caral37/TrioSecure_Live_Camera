import cv2
import torch
import torch.nn.functional as F
import numpy as np
import os
import json
from torchvision import transforms
from PIL import Image
from models import build_mobilenet_model, BasicCNN
import detection_config as cfg
from liveness import is_live

# === Configuration ===
MODELS_DIR = cfg.MODELS_DIR
CONFIDENCE_THRESHOLD = cfg.CONFIDENCE_THRESHOLD

def load_model(model_type='face', arch='mobilenet'):
    """
    Load a trained model and its classes.
    
    Args:
        model_type: 'face' or 'iris'
        arch: 'mobilenet' or 'cnn'
    
    Returns:
        model, classes, device, metadata
    """
    if model_type == 'face' and os.path.exists('bestmatch.pt'):
        model_path = 'bestmatch.pt'
        classes_path = 'bestmatch_classes.json'
        metadata_path = 'bestmatch_metadata.json'
    else:
        model_path = os.path.join(MODELS_DIR, f"{model_type}_{arch}_model.pth")
        classes_path = os.path.join(MODELS_DIR, f"{model_type}_classes.json")
        metadata_path = os.path.join(MODELS_DIR, f"{model_type}_{arch}_metadata.json")
    
    if not os.path.exists(model_path):
        print(f"ERROR: Model not found at {model_path}")
        return None, [], None, {}
    
    if not os.path.exists(classes_path):
        print(f"ERROR: Classes not found at {classes_path}")
        return None, [], None, {}
    
    try:
        # Load classes
        with open(classes_path, 'r') as f:
            classes = json.load(f)
        
        # Load metadata
        metadata = {}
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
        
        # Setup device
        device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        
        # Build and load model
        if arch == 'mobilenet':
            model = build_mobilenet_model(num_classes=len(classes), pretrained=False)
        else:
            model = BasicCNN(num_classes=len(classes))
            
        model.load_state_dict(torch.load(model_path, map_location=device))
        model.to(device)
        model.eval()
        
        print(f"[SUCCESS] Loaded {model_type} model with {len(classes)} classes")
        print(f"Classes: {classes}")
        
        return model, classes, device, metadata
    
    except Exception as e:
        print(f"ERROR loading model: {e}")
        return None, [], None, {}

def predict(model, img, classes, device):
    """
    Predict on a single image.
    
    Args:
        model: PyTorch model
        img: Image (BGR, numpy array)
        classes: List of class names
        device: torch device
        
    Returns:
        class_name, confidence
    """
    if model is None: 
        return "Unknown", 0.0
    
    try:
        # Preprocess
        transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])
        
        # Convert BGR to RGB and to PIL
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img_rgb)
        
        # Predict
        tensor = transform(pil_img).unsqueeze(0).to(device)
        
        with torch.no_grad():
            outputs = model(tensor)
            probs = F.softmax(outputs, dim=1)
            confidence, idx = torch.max(probs, 1)
        
        return classes[idx.item()], confidence.item()
    
    except Exception as e:
        print(f"ERROR during prediction: {e}")
        return "Error", 0.0

def test_on_webcam(model_type='face', arch='mobilenet'):
    """
    Real-time testing on webcam.
    
    Args:
        model_type: 'face' or 'iris'
        arch: 'mobilenet'
    """
    print("\n" + "="*60)
    print(f"=== Real-time {model_type.upper()} Testing ({arch.upper()}) ===")
    print("="*60)
    print(f"Confidence threshold: {CONFIDENCE_THRESHOLD*100:.0f}%")
    print("Press 'q' to quit")
    print("="*60 + "\n")
    
    # Load Model
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    model, classes, device, metadata = load_model(model_type, arch)
    
    if not model:
        print(f"ERROR: Could not load {model_type} model. Run trainer.py first.")
        return

    # Load face detector for face testing
    face_cascade = None
    eye_cascade = None
    if model_type == 'face':
        face_cascade = cv2.CascadeClassifier(cfg.HAAR_FACE_CASCADE)
    elif model_type == 'iris':
        eye_cascade = cv2.CascadeClassifier(cfg.HAAR_EYE_CASCADE)

    # Open webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Could not open webcam.")
        return

    # Set camera resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Draw info
            cv2.putText(frame, f"Testing: {model_type.upper()}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            cv2.putText(frame, f"Frames: {frame_count}", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
            cv2.putText(frame, "Press 'q' to quit", (10, 450),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            if model_type == 'face':
                # Face detection
                faces = face_cascade.detectMultiScale(
                    gray, 
                    cfg.FACE_SCALE_FACTOR, 
                    cfg.FACE_MIN_NEIGHBORS, 
                    minSize=cfg.FACE_MIN_SIZE
                )
                
                for (x, y, w, h) in faces:
                    face_img = frame[y:y+h, x:x+w]
                    
                    # Liveness Check
                    is_real, liveness_score, reason = is_live(frame, (x, y, w, h))
                    
                    # Identity Prediction
                    name, confidence = predict(model, face_img, classes, device)
                    
                    # Color based on confidence and liveness
                    is_confident = confidence > CONFIDENCE_THRESHOLD
                    verified = is_confident and is_real
                    color = (0, 255, 0) if verified else (0, 0, 255)
                    
                    label = f"{name}: {confidence*100:.1f}%"
                    cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                    cv2.putText(frame, label, (x, y-10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                    
                    # Liveness Info
                    liveness_label = f"Live: {'YES' if is_real else 'NO'} ({liveness_score:.2f})"
                    cv2.putText(frame, liveness_label, (x, y+h+20),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                    
                    if verified:
                        cv2.putText(frame, "VERIFIED", (x, y+h+40),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    elif not is_real:
                        cv2.putText(frame, reason, (x, y+h+40),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
            
            elif model_type == 'iris':
                # Eye detection
                eyes = eye_cascade.detectMultiScale(
                    gray, 
                    cfg.EYE_SCALE_FACTOR, 
                    cfg.EYE_MIN_NEIGH_MIN_NEIGHBORS if hasattr(cfg, 'EYE_MIN_NEIGHBORS') else 5
                )
                
                for (x, y, w, h) in eyes:
                    eye_img = frame[y:y+h, x:x+w]
                    name, confidence = predict(model, eye_img, classes, device)
                    
                    # Color based on confidence
                    is_confident = confidence > CONFIDENCE_THRESHOLD
                    color = (0, 255, 0) if is_confident else (0, 0, 255)
                    
                    label = f"{name}: {confidence*100:.1f}%"
                    cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                    cv2.putText(frame, label, (x, y-10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

            cv2.imshow(f'Testing {model_type.upper()} Model', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("\nStopping test...")
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()
    
    print(f"[INFO] Test completed. Processed {frame_count} frames.")

def test_on_image(model_type='face', arch='mobilenet', image_path=None):
    """
    Test on a single image file.
    
    Args:
        model_type: 'face' or 'iris'
        image_path: Path to image file
    """
    if not image_path:
        image_path = input("Enter image path: ").strip()
    
    if not os.path.exists(image_path):
        print(f"ERROR: Image not found: {image_path}")
        return
    
    # Load model
    # Try to detect arch from metadata if available, else ask or default
    arch = 'mobilenet'
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    model, classes, device, metadata = load_model(model_type, arch)
    
    if not model:
        print(f"ERROR: Could not load {model_type} model.")
        return
    
    # Load image
    img = cv2.imread(image_path)
    if img is None:
        print(f"ERROR: Could not read image: {image_path}")
        return
    
    # Predict
    name, confidence = predict(model, img, classes, device)
    
    print(f"\n[RESULT] Prediction: {name}")
    print(f"[RESULT] Confidence: {confidence*100:.2f}%")
    
    # Display
    img_display = img.copy()
    cv2.putText(img_display, f"{name}: {confidence*100:.1f}%", (10, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
    cv2.imshow('Test Result', img_display)
    print("\nPress any key to close...")
    cv2.waitKey(0)
    cv2.destroyAllWindows()

def main():
    arch = 'mobilenet'
    while True:
        print("\n" + "="*60)
        print(f"Model Testing Menu (Current Arch: {arch.upper()})")
        print("="*60)
        print("1. Test Face Model on Webcam")
        print("2. Test Iris Model on Webcam")
        print("3. Test Face Model on Image")
        print("4. Test Iris Model on Image")
        print(f"5. Switch Architecture (Current: {arch.upper()})")
        print("6. Exit")
        choice = input("\nEnter choice (1-6): ").strip()
        
        if choice == '1':
            test_on_webcam('face', arch)
        elif choice == '2':
            test_on_webcam('iris', arch)
        elif choice == '3':
            test_on_image('face', arch)
        elif choice == '4':
            test_on_image('iris', arch)
        elif choice == '5':
            arch = 'cnn' if arch == 'mobilenet' else 'mobilenet'
            print(f"Architecture switched to {arch.upper()}")
        elif choice == '6':
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
