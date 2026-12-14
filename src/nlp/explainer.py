import os
import sys
import json

# Ensure src in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from llm_explain import generate_explanation, generate_biometric_analysis, generate_email_content

class NLPExplainer:
    """
    Converts authentication outcomes into human-readable natural language explanations.
    """
    @staticmethod
    def get_status_message(score, access_granted, security_report=None):
        explanation = generate_explanation(score)
        
        if security_report and security_report.get('is_anomaly'):
            return f"SECURITY ALERT: {security_report.get('observation')} " + explanation
            
        return explanation

    @staticmethod
    def get_detailed_analysis(face_score, iris_score):
        return generate_biometric_analysis(face_score, iris_score)

    @staticmethod
    def get_email_briefing(username):
        return generate_email_content(username)

    @staticmethod
    def format_full_response(verify_result, username):
        """Standardized format for the Trio Verification outcome."""
        res = verify_result
        explanation = NLPExplainer.get_status_message(res['match_score'], res['access_granted'], res['security_report'])
        details = NLPExplainer.get_detailed_analysis(res['match_breakdown']['face_score'], res['match_breakdown']['iris_score'])
        
        status_text = "ACCESS GRANTED" if res['access_granted'] else "ACCESS DENIED"
        full_msg = f"[{status_text}] {explanation}\n\n{details}"
        
        return full_msg
