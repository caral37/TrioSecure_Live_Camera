import cv2
import time
import os
import detection_config as cfg
from liveness import is_live

def test_rejection():
    """
    Test script to verify that the system correctly rejects background objects.
    It will monitor for 10 seconds and report any false positives.
    """
    print("\n" + "="*60)
    print("=== Background Rejection Verification ===")
    print("="*60)
    print("POINT CAMERA AT THE BACKGROUND (Empty Area)")
    print("Monitoring for 10 seconds...")
    print("="*60 + "\n")

    face_cascade = cv2.CascadeClassifier(cfg.HAAR_FACE_CASCADE)
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("[ERROR] Could not open webcam.")
        return

    start_time = time.time()
    detections = 0
    verified_outputs = 0
    frames_processed = 0

    try:
        while time.time() - start_time < 10:
            ret, frame = cap.read()
            if not ret: break
            
            frames_processed += 1
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces with STRICT parameters
            faces = face_cascade.detectMultiScale(
                gray, 
                cfg.FACE_SCALE_FACTOR, 
                cfg.FACE_MIN_NEIGHBORS, 
                minSize=cfg.FACE_MIN_SIZE
            )
            
            if len(faces) > 0:
                detections += 1
                for (x, y, w, h) in faces:
                    is_real, score, _ = is_live(frame, (x, y, w, h))
                    if is_real:
                        verified_outputs += 1
            
            # Visual feedback
            display_frame = frame.copy()
            cv2.putText(display_frame, f"Time: {10 - int(time.time() - start_time)}s", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(display_frame, f"Detections: {detections}", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1)
            
            for (x, y, w, h) in faces:
                cv2.rectangle(display_frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
            
            cv2.imshow("Verification - Testing Background Rejection", display_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()

    print("\n" + "="*60)
    print("VERIFICATION RESULTS")
    print("="*60)
    print(f"Total frames processed: {frames_processed}")
    print(f"Raw Face Detections: {detections}")
    print(f"Liveness Passes: {verified_outputs}")
    
    if detections == 0:
        print("\n[SUCCESS] Background was perfectly rejected by Haar Cascade.")
    elif verified_outputs == 0:
        print("\n[SUCCESS] Some patterns were detected, but Liveness Check rejected them.")
    else:
        print(f"\n[WARNING] {verified_outputs} false positives reached verification stage.")
        print("Consider increasing FACE_MIN_NEIGHBORS or improving liveness weights.")
    print("="*60 + "\n")

if __name__ == "__main__":
    test_rejection()
