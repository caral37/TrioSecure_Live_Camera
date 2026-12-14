import os
import sys
import cv2
import numpy as np

# Ensure src in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from encode import encode_image

class BiometricProcessor:
    """
    Handles extraction and encoding of biometric features from raw images.
    Converts images into encrypted pixel-level/feature representations.
    """
    @staticmethod
    def process_image(image_path):
        """Standard pipeline for registration and login images."""
        if not os.path.exists(image_path):
            return None
        
        # Currently wraps existing encode_image logic
        # Could be expanded with more advanced preprocessing (denoising, etc.)
        templates = encode_image(image_path)
        return templates

    @staticmethod
    def extract_face_roi(frame, face_box):
        x, y, w, h = face_box
        return frame[y:y+h, x:x+w]
