import cv2
import torch
import torch.nn.functional as F
import numpy as np
import os
import json
import time
from torchvision import transforms
from PIL import Image

# Import local modules
from models import build_mobilenet_model
import detection_config as cfg
from liveness import is_live

class TrioSecureFaceDetector:
    def __init__(self, model_path=cfg.DEFAULT_FACE_MODEL, classes_path=cfg.DEFAULT_FACE_CLASSES):
        # Load Haar Cascades
        self.face_cascade = cv2.CascadeClassifier(cfg.HAAR_FACE_CASCADE)
        self.eye_cascade = cv2.CascadeClassifier(cfg.HAAR_EYE_CASCADE)
        
        # Device Setup
        self.device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        print(f"[INFO] Using device: {self.device}")
        
        # Load Classes
        self.classes = []
        if os.path.exists(classes_path):
            with open(classes_path, 'r') as f:
                self.classes = json.load(f)
            print(f"[INFO] Loaded {len(self.classes)} identity classes.")
        else:
            print(f"[ERROR] Classes file not found: {classes_path}")
            
        # Load MobileNet Model
        self.model = None
        if os.path.exists(model_path) and self.classes:
            try:
                self.model = build_mobilenet_model(num_classes=len(self.classes), pretrained=False)
                self.model.load_state_dict(torch.load(model_path, map_location=self.device))
                self.model.to(self.device)
                self.model.eval()
                print(f"[SUCCESS] MobileNet Face Model loaded from {model_path}")
            except Exception as e:
                print(f"[ERROR] Failed to load model: {e}")
        else:
            print(f"[WARNING] Model file not found: {model_path}. Detection only Mode.")

        # Preprocessing Transform
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])

    def predict_identity(self, face_img):
        """Perform identification using MobileNet model."""
        if self.model is None:
            return "Unknown", 0.0
            
        try:
            # Convert BGR (OpenCV) to RGB (PIL)
            img_rgb = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(img_rgb)
            
            # Preprocess and Inference
            tensor = self.transform(pil_img).unsqueeze(0).to(self.device)
            
            with torch.no_grad():
                outputs = self.model(tensor)
                probs = F.softmax(outputs, dim=1)
                confidence, idx = torch.max(probs, 1)
                
            return self.classes[idx.item()], confidence.item()
        except Exception as e:
            print(f"[ERROR] Prediction error: {e}")
            return "Error", 0.0

    def run_live(self):
        """Run real-time detection and identification."""
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("[ERROR] Could not open webcam.")
            return

        print("\n" + "="*50)
        print("TrioSecure MobileNet Face Detection")
        print("Press 'q' to quit")
        print("="*50 + "\n")

        fps_start_time = time.time()
        fps_frame_count = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            fps_frame_count += 1
            elapsed_time = time.time() - fps_start_time
            fps = fps_frame_count / elapsed_time if elapsed_time > 0 else 0
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # 1. Face Detection (Haar Cascade)
            faces = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=cfg.FACE_SCALE_FACTOR, 
                minNeighbors=cfg.FACE_MIN_NEIGHBORS, 
                minSize=cfg.FACE_MIN_SIZE
            )
            
            for (x, y, w, h) in faces:
                face_roi = frame[y:y+h, x:x+w]
                
                # 2. Liveness Check
                is_real, liveness_score, reason = is_live(frame, (x, y, w, h))
                
                # 3. Identify (MobileNet)
                name, confidence = self.predict_identity(face_roi)
                
                # Verification Logic: Both identity and liveness must pass
                id_verified = confidence >= cfg.CONFIDENCE_THRESHOLD
                verified = id_verified and is_real
                
                color = cfg.COLOR_MATCH if verified else cfg.COLOR_NO_MATCH
                
                # Draw Face Bounding Box
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, cfg.LINE_THICKNESS)
                
                # Label Identity and Confidence
                label = f"{name} ({confidence*100:.1f}%)"
                cv2.putText(frame, label, (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, cfg.FONT_SCALE, color, 2)
                
                # Display Liveness Stats
                liveness_label = f"Live: {'YES' if is_real else 'NO'} ({liveness_score:.2f})"
                cv2.putText(frame, liveness_label, (x, y+h+20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                
                if not is_real:
                    cv2.putText(frame, reason, (x, y+h+40), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)

                if verified:
                    cv2.putText(frame, "VERIFIED", (x, y+h+60), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, cfg.COLOR_MATCH, 2)

                # 4. Eye Detection within Face (Optional Context)
                roi_gray = gray[y:y+h, x:x+w]
                eyes = self.eye_cascade.detectMultiScale(
                    roi_gray,
                    scaleFactor=cfg.EYE_SCALE_FACTOR,
                    minNeighbors=cfg.EYE_MIN_NEIGHBORS,
                    minSize=cfg.EYE_MIN_SIZE
                )
                for (ex, ey, ew, eh) in eyes:
                    cv2.rectangle(frame, (x+ex, y+ey), (x+ex+ew, y+ey+eh), (0, 255, 255), 1)

            # Display Stats
            cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, cfg.COLOR_INFO, 2)
            cv2.putText(frame, f"Faces: {len(faces)}", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, cfg.COLOR_INFO, 1)

            cv2.imshow('TrioSecure - Face Detection (MobileNet Verified)', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    detector = TrioSecureFaceDetector()
    detector.run_live()
