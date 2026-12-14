
import sys
import os
import cv2

# Add the project directory to sys.path
project_dir = r"c:\Users\asus\Downloads\TrioSecure_Live_Camera"
sys.path.append(project_dir)

from encode import encode_image

def verify_iris_detection():
    image_path = 'register.jpg'
    
    if not os.path.exists(os.path.join(project_dir, image_path)):
        print(f"Error: {image_path} not found.")
        return

    print(f"Testing iris detection on {image_path}...")
    
    # Run encoding
    result = encode_image(image_path)
    
    if result is None:
        print("FAILURE: No face or eyes detected.")
    elif 'iris' in result:
        print("SUCCESS: Iris detected and encoded.")
        print(f"Iris vector shape: {result['iris'].shape}")
    else:
        print("PARTIAL FAILURE: Face detected but Iris Missing (User should be None in this case).")

if __name__ == "__main__":
    verify_iris_detection()
