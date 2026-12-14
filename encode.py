import cv2
import numpy as np
import os
import torch
import json
from torchvision import transforms
from PIL import Image
from models import build_mobilenet_model, BasicCNN, FeatureExtractor

SECRET_KEY = 77
FACE_CLASSES_PATH = 'bestmatch_classes.json' if os.path.exists('bestmatch_classes.json') else os.path.join('models', 'face_classes.json')
IRIS_CLASSES_PATH = os.path.join('models', 'iris_classes.json')

# New dynamic model path selection
DEFAULT_ARCH = 'mobilenet'
def get_model_path(mtype, arch=DEFAULT_ARCH):
    # PRIORITIZE bestmatch.pt if it's a face model
    if mtype == 'face' and os.path.exists('bestmatch.pt'):
        return 'bestmatch.pt'
        
    path = os.path.join('models', f'{mtype}_{arch}_model.pth')
    if not os.path.exists(path):
        # Fallback to generic name if arch-specific isn't found
        path = os.path.join('models', f'{mtype}_model.pth')
    return path

FACE_MODEL_PATH = get_model_path('face')
IRIS_MODEL_PATH = get_model_path('iris')

# Load Haar Cascades
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

# Device config
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")

# Global variables
face_extractor = None
iris_extractor = None

def load_dl_model(model_path, classes_path):
    if not os.path.exists(model_path) or not os.path.exists(classes_path):
        return None
    
    try:
        # Determine num_classes from JSON
        with open(classes_path, 'r') as f:
            classes = json.load(f)
        num_classes = len(classes)
        
        # Determine arch from model_path naming or metadata
        if 'bestmatch.pt' in model_path.lower() or 'mobilenet' in model_path.lower():
            arch = 'mobilenet'
        else:
            arch = 'cnn'
        
        # Build Model
        if arch == 'mobilenet':
            model = build_mobilenet_model(num_classes=num_classes, pretrained=False)
        else:
            model = BasicCNN(num_classes=num_classes)
            
        model.load_state_dict(torch.load(model_path, map_location=device))
        model = model.to(device)
        model.eval()
        
        # Wrap in Feature Extractor
        return FeatureExtractor(model)
    except Exception as e:
        print(f"Failed to load model {model_path}: {e}")
        return None

# Attempt to load models
print("Loading Face Model...")
face_extractor = load_dl_model(FACE_MODEL_PATH, FACE_CLASSES_PATH)
if face_extractor: print("[SUCCESS] Face model loaded.")
else: print("[WARNING] Face model failed to load. Using fallback.")

print("Loading Iris Model...")
iris_extractor = load_dl_model(IRIS_MODEL_PATH, IRIS_CLASSES_PATH)
if iris_extractor: print("[SUCCESS] Iris model loaded.")
else: print("[WARNING] Iris model failed to load. Using fallback.")

# Preprocessing for Inference
inference_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

def get_dl_embedding(extractor, img_bgr):
    """
    Helper to extract embeddings using PyTorch MobileNetV2
    """
    if extractor is None:
        return None
        
    try:
        # Convert BGR (OpenCV) to RGB (PIL)
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img_rgb)
        
        # Transform
        img_tensor = inference_transform(pil_img)
        img_tensor = img_tensor.unsqueeze(0).to(device) # Add batch dimension
        
        # Inference
        with torch.no_grad():
            embedding = extractor(img_tensor)
            
        return embedding.cpu().numpy().flatten()
    except Exception as e:
        print(f"DL Embedding error: {e}")
        return None

from liveness import is_live

# ... elsewhere ...

def align_face(img, eyes):
    """
    Rotates the face image so that the eyes are horizontally aligned.
    """
    if len(eyes) < 2:
        return img
    
    # Get centers of two largest eyes
    eye_centers = []
    # Sort eyes by area and take top 2
    sorted_eyes = sorted(eyes, key=lambda r: r[2]*r[3], reverse=True)[:2]
    for (ex, ey, ew, eh) in sorted_eyes:
        eye_centers.append((ex + ew//2, ey + eh//2))
    
    # Ensure left eye is first
    (x1, y1), (x2, y2) = sorted(eye_centers, key=lambda c: c[0])
        
    dy = y2 - y1
    dx = x2 - x1
    angle = np.degrees(np.arctan2(dy, dx))
    
    # Rotate around center of eyes
    center = (float((x1 + x2) // 2), float((y1 + y2) // 2))
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    
    h, w = img.shape[:2]
    aligned_img = cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC)
    return aligned_img

def encode_image(path):
    try:
        img = cv2.imread(path)
        if img is None:
            return None
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
        # Detect faces
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        if len(faces) == 0:
            return None
            
        # Find largest face
        largest_face = max(faces, key=lambda rect: rect[2] * rect[3])
        x, y, w, h = largest_face

        # --- Liveness Detection Update ---
        live, liveness_score, liveness_reason = is_live(img, face_box=(x, y, w, h))
        print(f"LIVENESS CHECK: Live={live}, Score={liveness_score:.4f}, Reason='{liveness_reason}'")
        if not live:
             print(f"SPOOFING ALERT: {liveness_reason}")
             return None 
        
        # Crop Face
        face_img = img[y:y+h, x:x+w]
        face_gray = gray[y:y+h, x:x+w]
        
        # Detect Eyes (for alignment)
        eyes = eye_cascade.detectMultiScale(face_gray, scaleFactor=1.1, minNeighbors=5, minSize=(10, 10))
        
        # --- ROBUSTNESS: Face Alignment ---
        if len(eyes) >= 2:
            face_img = align_face(face_img, eyes)
            face_gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
            # Re-detect eyes on aligned face for iris extraction
            eyes = eye_cascade.detectMultiScale(face_gray, scaleFactor=1.1, minNeighbors=5, minSize=(10, 10))
        
        # --- ROBUSTNESS: Lighting Normalization (CLAHE) ---
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        face_gray_norm = clahe.apply(face_gray)
        # Use normalized face for encoding
        face_img_norm = cv2.cvtColor(face_gray_norm, cv2.COLOR_GRAY2BGR)

        # --- FACE ENCODING ---
        if face_extractor:
            face_encoded = get_dl_embedding(face_extractor, face_img_norm)
        else:
            face_resized = cv2.resize(face_gray_norm, (100, 100))
            face_encoded = np.bitwise_xor(face_resized, SECRET_KEY).flatten()

        if len(eyes) == 0:
            print("No eyes detected. Proceeding with face-only encoding.")
            iris_encoded = None
        else:
            # --- IRIS/EYE ENCODING ---
            ex, ey, ew, eh = max(eyes, key=lambda rect: rect[2] * rect[3])
            eye_img = face_img_norm[ey:ey+eh, ex:ex+ew]
            eye_gray = face_gray_norm[ey:ey+eh, ex:ex+ew]
            
            if iris_extractor:
                iris_encoded = get_dl_embedding(iris_extractor, eye_img)
            else:
                eye_resized = cv2.resize(eye_gray, (50, 50))
                iris_encoded = np.bitwise_xor(eye_resized, SECRET_KEY).flatten()
        
        return {
            'face': face_encoded,
            'iris': iris_encoded,
            'face_width': int(w)
        }
    except Exception as e:
        print(f"Encoding error: {e}")
        return None
