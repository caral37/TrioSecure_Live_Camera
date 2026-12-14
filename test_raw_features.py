import cv2
import numpy as np
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
from match import calculate_cosine

def get_raw_model():
    model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
    # Use features + global avg pool as embedding
    extractor = nn.Sequential(
        model.features,
        nn.AdaptiveAvgPool2d((1, 1))
    )
    extractor.eval()
    return extractor

def get_embedding(extractor, img_path):
    img = cv2.imread(img_path)
    if img is None: return None
    
    # Detect face (simplified for debug)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.1, 5)
    if len(faces) == 0: return None
    x, y, w, h = max(faces, key=lambda r: r[2]*r[3])
    face_img = img[y:y+h, x:x+w]
    
    # Preprocess
    img_rgb = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(img_rgb)
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    tensor = transform(pil_img).unsqueeze(0)
    
    with torch.no_grad():
        embedding = extractor(tensor)
    return embedding.flatten().numpy()

def test_raw():
    extractor = get_raw_model()
    reg_emb = get_embedding(extractor, "register.jpg")
    log_emb = get_embedding(extractor, "login.jpg")
    
    if reg_emb is not None and log_emb is not None:
        score = calculate_cosine(reg_emb, log_emb)
        print(f"RAW Similarity (ImageNet Features): {score:.4f}")
        
        # Test against itself
        score_self = calculate_cosine(reg_emb, reg_emb)
        print(f"RAW Self-Similarity: {score_self:.4f}")
    else:
        print("Failed to extract embeddings.")

if __name__ == "__main__":
    test_raw()
