import cv2
import os

def verify_xml_model(model_path, model_name):
    print(f"Verifying {model_name} model at {model_path}...")
    if not os.path.exists(model_path):
        print(f"Error: {model_path} does not exist.")
        return False
    
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(model_path)
        print(f"Successfully loaded {model_name} model.")
        return True
    except Exception as e:
        print(f"Error loading {model_name} model: {e}")
        return False

if __name__ == "__main__":
    face_ok = verify_xml_model("models/face_model.xml", "Face")
    iris_ok = verify_xml_model("models/iris_model.xml", "Iris")
    
    if face_ok and iris_ok:
        print("\nAll models verified successfully!")
    else:
        print("\nSome models failed verification.")
