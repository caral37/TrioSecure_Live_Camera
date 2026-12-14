import cv2
import os
import sys
from pathlib import Path

# Configuration
DATASET_ROOT = "MobileNet_Live_Dataset/dataset"
SAMPLES_TO_COLLECT = 50
FACE_MODEL = "models"  # Model save folder

def ensure_directory_structure():
    """Create the required directory structure."""
    structure = [
        os.path.join(DATASET_ROOT, "face"),
        os.path.join(DATASET_ROOT, "iris"),
        FACE_MODEL
    ]
    for dir_path in structure:
        os.makedirs(dir_path, exist_ok=True)
    print("[INFO] Directory structure verified.")

def create_dataset():
    """Collect live dataset from webcam for a person."""
    print("\n" + "="*50)
    print("=== Live Dataset Creator (Face & Iris) ===")
    print("="*50)
    
    name = input("\nEnter the name of the person: ").strip()
    if not name:
        print("ERROR: Name cannot be empty.")
        return

    # Create directories
    face_dir = os.path.join(DATASET_ROOT, "face", name)
    iris_dir = os.path.join(DATASET_ROOT, "iris", name)
    
    os.makedirs(face_dir, exist_ok=True)
    os.makedirs(iris_dir, exist_ok=True)
    
    print(f"\n[INFO] Created directories:")
    print(f"  - Face: {face_dir}")
    print(f"  - Iris: {iris_dir}")
    print(f"[INFO] We will collect {SAMPLES_TO_COLLECT} samples from your webcam")
    print("[INFO] Look directly at the camera for best results")
    print("[INFO] Press 'q' to quit early, any other key to continue\n")

    # Load Haarcascades
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

    if face_cascade.empty() or eye_cascade.empty():
        print("ERROR: Could not load face/eye cascade classifiers.")
        return

    print("\n[CAMERA SETUP]")
    print("1. Use default webcam (Index 0)")
    print("2. Use IP Camera (Mobile App like 'IP Webcam')")
    cam_choice = input("Select camera source (1-2): ").strip()
    
    if cam_choice == '2':
        url = input("Enter IP Camera URL (e.g., http://192.168.1.5:8080/video): ").strip()
        cap = cv2.VideoCapture(url)
    else:
        cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("ERROR: Could not open camera source.")
        return

    # Set camera resolution (only for local webcam)
    if cam_choice != '2':
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    count = 0
    face_count = 0
    iris_count = 0
    
    while count < SAMPLES_TO_COLLECT:
        ret, frame = cap.read()
        if not ret:
            print("ERROR: Failed to read from camera.")
            break

        # Mirror frame
        frame = cv2.flip(frame, 1)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5, minSize=(100, 100))

        # UI Overlay
        cv2.rectangle(frame, (160, 120), (480, 360), (255, 255, 255), 1) # Guide box
        cv2.putText(frame, f"Identity: {name}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Samples: {count}/{SAMPLES_TO_COLLECT}", (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        
        if len(faces) > 0:
            (x, y, w, h) = max(faces, key=lambda rect: rect[2] * rect[3])
            
            # Check if face is in guide box
            is_centered = x > 160 and (x+w) < 480 and y > 120 and (y+h) < 360
            color = (0, 255, 0) if is_centered else (0, 0, 255)
            
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            
            if is_centered:
                cv2.putText(frame, "HOLD STILL...", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
                # Save Face
                face_img = frame[y:y+h, x:x+w]
                face_path = os.path.join(face_dir, f"face_{count:03d}.jpg")
                cv2.imwrite(face_path, face_img)
                face_count += 1
                
                # Detect Iris
                roi_gray = gray[y:y+h, x:x+w]
                roi_color = frame[y:y+h, x:x+w]
                eyes = eye_cascade.detectMultiScale(roi_gray, 1.1, 5)
                
                if len(eyes) > 0:
                    (ex, ey, ew, eh) = max(eyes, key=lambda rect: rect[2] * rect[3])
                    eye_img = roi_color[ey:ey+eh, ex:ex+ew]
                    iris_path = os.path.join(iris_dir, f"iris_{count:03d}.jpg")
                    cv2.imwrite(iris_path, eye_img)
                    iris_count += 1
                
                count += 1
            else:
                cv2.putText(frame, "CENTER YOUR FACE", (160, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        cv2.imshow('TrioSecure Dataset Collector', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    
    if count >= SAMPLES_TO_COLLECT:
        print("\n" + "="*50)
        print("[SUCCESS] Dataset collection complete!")
        print(f"  - Face images: {face_count}")
        print(f"  - Iris images: {iris_count}")
        print("="*50)
    else:
        print("\n[WARNING] Dataset collection incomplete.")

def list_dataset():
    """List all collected datasets."""
    print("\n" + "="*50)
    print("=== Available Datasets ===")
    print("="*50)
    
    face_path = os.path.join(DATASET_ROOT, "face")
    if os.path.exists(face_path):
        names = [d for d in os.listdir(face_path) if os.path.isdir(os.path.join(face_path, d))]
        if names:
            print(f"\nFound {len(names)} person(s):")
            for name in names:
                face_count = len(os.listdir(os.path.join(face_path, name)))
                print(f"  - {name}: {face_count} samples")
        else:
            print("\nNo datasets found. Run create_dataset() first.")
    else:
        print("\nDataset folder not found. Run create_dataset() first.")
    print("="*50)

def main():
    """Main menu."""
    ensure_directory_structure()
    
    while True:
        print("\n" + "="*50)
        print("Dataset Management Menu")
        print("="*50)
        print("1. Collect new dataset for a person")
        print("2. List collected datasets")
        print("3. Exit")
        choice = input("\nEnter choice (1-3): ").strip()
        
        if choice == '1':
            create_dataset()
        elif choice == '2':
            list_dataset()
        elif choice == '3':
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
