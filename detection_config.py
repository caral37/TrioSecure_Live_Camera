# Detection Configuration for TrioSecure

# Paths to Haar Cascade XML files (OpenCV defaults)
import cv2
import os

HAAR_FACE_CASCADE = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
HAAR_EYE_CASCADE = cv2.data.haarcascades + 'haarcascade_eye.xml'

# Detection Parameters
FACE_SCALE_FACTOR = 1.3
FACE_MIN_NEIGHBORS = 10
FACE_MIN_SIZE = (80, 80)

EYE_SCALE_FACTOR = 1.1
EYE_MIN_NEIGHBORS = 8
EYE_MIN_SIZE = (10, 10)

# Recognition Parameters
CONFIDENCE_THRESHOLD = 0.75  # Minimum confidence to verify identity
MODELS_DIR = "models"

# Use bestmatch if it exists, otherwise fallback to models folder
DEFAULT_FACE_MODEL = "bestmatch.pt" if os.path.exists("bestmatch.pt") else os.path.join(MODELS_DIR, "face_model.pth")
DEFAULT_FACE_CLASSES = "bestmatch_classes.json" if os.path.exists("bestmatch_classes.json") else os.path.join(MODELS_DIR, "face_classes.json")

# Display Settings
COLOR_MATCH = (0, 255, 0)      # Green for recognized
COLOR_NO_MATCH = (0, 0, 255)   # Red for unrecognized
COLOR_INFO = (255, 255, 0)     # Cyan/Yellow for info text
LINE_THICKNESS = 2
FONT_SCALE = 0.7
