import os
import sys

# Ensure src in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.database.manager import save_user, get_user, get_all_users, log_auth_attempt
from src.verification.engine import TrioVerificationEngine
from src.nlp.explainer import NLPExplainer
from src.preprocessing.processor import BiometricProcessor
from src.reporting.monitor import ReportingMonitor
from email_utils import send_access_notification
from llm_explain import generate_email_content
from match import similarity_score

class AuthManager:
    """
    User Authentication Module: Handles user registration, secure login, and session management.
    Orchestrates logic between other sub-modules.
    """
    def __init__(self):
        self.verifier = TrioVerificationEngine(threshold=0.70)
        self.processor = BiometricProcessor()
        self.explainer = NLPExplainer()
        self.monitor = ReportingMonitor()

    def register_user(self, username, email, image_path):
        """Unified registration flow."""
        templates = self.processor.process_image(image_path)
        if not templates:
            return False, "Failed to extract biometric features."
            
        # --- Biometric Duplication Check ---
        users = get_all_users()
        for existing_user, user_info in users.items():
            db_templates = user_info.get('data')
            if db_templates:
                score = similarity_score(templates, db_templates)
                if score >= self.verifier.threshold:
                    return False, f"Biometric duplicate detected. This face/iris is already registered."
        # -----------------------------------
        
        success = save_user(username, templates, email)
        if success:
            self.monitor.log_event("REGISTRATION", f"User {username} registered successfully.")
            return True, "Registration successful."
        return False, "Database error."

    def authenticate_user(self, image_path, frame=None, face_box=None):
        """Unified authentication flow using the 3-stage Trio Verification process."""
        current_templates = self.processor.process_image(image_path)
        if not current_templates:
            return {
                "access_granted": False,
                "explanation": "Biometric features not detected. Please Ensure good lighting."
            }

        users = get_all_users()
        best_result = None
        best_user = "Unknown"

        for username, user_info in users.items():
            db_templates = user_info['data']
            # Perform Trio Verification
            res = self.verifier.verify(current_templates, db_templates, frame, face_box, username)
            
            if best_result is None or res['match_score'] > best_result['match_score']:
                best_result = res
                best_user = username

        if not best_result:
            return {"access_granted": False, "explanation": "No matching user found."}

        # Format human-readable explanation
        explanation = self.explainer.format_full_response(best_result, best_user)
        
        # Log to database
        log_auth_attempt(
            best_user,
            best_result['match_score'],
            "SUCCESS" if best_result['access_granted'] else "DENIED",
            explanation
        )
        
        # Monitor log
        self.monitor.log_event("LOGIN_ATTEMPT", f"User: {best_user}, Granted: {best_result['access_granted']}")

        # Trigger Email Notification on Success
        if best_result['access_granted']:
            user_email = users.get(best_user, {}).get('email')
            if user_email:
                email_content = generate_email_content(best_user)
                send_access_notification(user_email, best_user, email_content)

        return {
            "access_granted": best_result['access_granted'],
            "user": best_user if best_result['access_granted'] else "Unknown",
            "score": best_result['match_score'],
            "explanation": explanation,
            "verification_details": best_result
        }
