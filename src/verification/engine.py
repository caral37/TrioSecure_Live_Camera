import os
import sys
import numpy as np

# Ensure src in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from match import detailed_similarity_score
from liveness import is_live
from llm_explain import validate_security_integrity, analyze_biometric_image

class TrioVerificationEngine:
    """
    Performs a three-stage verification process:
    1. Encoded feature comparison (Face + Iris)
    2. Liveness detection (Moire, Blur, Bezel, etc.)
    3. LLM-based anomaly detection
    """
    def __init__(self, threshold=0.70):
        self.threshold = threshold

    def verify(self, current_encoded, db_encoded, frame, face_box, username="Unknown"):
        # Stage 1: Feature Comparison
        match_breakdown = detailed_similarity_score(current_encoded, db_encoded)
        match_score = match_breakdown['combined_score']
        
        # Stage 2: Liveness Check
        is_real, liveness_score, liveness_reason = is_live(frame, face_box)
        
        # Stage 3: LLM Anomaly Detection
        security_report_raw = validate_security_integrity(match_score, username)
        import json
        try:
            security_report = json.loads(security_report_raw)
        except:
            security_report = {"risk_level": "UNKNOWN", "observation": security_report_raw, "is_anomaly": False}

        # Stage 4: LLM Vision Audit (Comprehensive Spooking Detection)
        # Note: In a production real-time system, this might be triggered asynchronously 
        # for suspicious attempts, but here we integrate it as a final gate.
        vision_report = {"is_spoof": False, "risk_level": "LOW", "reason": "System internal check"}
        
        # We can pass an image path if the engine is called with one, 
        # or we assume the frame is saved temporarily.
        # For demonstration, we use a temporary file if frame is provided.
        temp_capture = "last_verif_capture.jpg"
        import cv2
        cv2.imwrite(temp_capture, frame)
        vision_report = analyze_biometric_image(temp_capture)

        # Final Decision
        # Access is granted if:
        # - Match score exceeds threshold
        # - Liveness check passes
        # - No security anomaly detected by LLM
        # - Vision Audit does not flag a spoof
        is_spoof = vision_report.get('is_spoof', False)
        access_granted = (match_score >= self.threshold) and is_real and not security_report.get('is_anomaly', False) and not is_spoof
        
        return {
            "access_granted": access_granted,
            "match_score": match_score,
            "match_breakdown": match_breakdown,
            "liveness_status": is_real,
            "liveness_score": liveness_score,
            "liveness_reason": liveness_reason,
            "security_report": security_report,
            "vision_report": vision_report,
            "security_report_raw": security_report_raw
        }
