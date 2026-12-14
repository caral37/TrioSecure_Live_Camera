import sys
import os
import json
import numpy as np

# Mock Flask request
class MockRequest:
    def get_json(self):
        return {"image": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgwJR8nMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAABAABDAREAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAAAP/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8XABQRAQAAAAAAAAAAAAAAAAAAAAD/2gAMAwEAAhEBASURB context..."}

def simulate_login():
    print("Starting Login Simulation...")
    try:
        from app import app
        from database import get_all_users
        import database
        from llm_explain import generate_explanation, validate_security_integrity
        from match import similarity_score
        
        # 1. Check users
        users = get_all_users()
        print(f"Users in DB: {list(users.keys())}")
        if not users:
            print("ERROR: No users in DB. Login will fail by design.")
            return

        # 2. Simulate logic
        best_user = list(users.keys())[0]
        user_info = users[best_user]
        print(f"Testing with user: {best_user}")
        
        # Mock encoding
        encoded_login = user_info['data'] 
        
        # Similarity
        score = similarity_score(encoded_login, user_info['data'])
        print(f"Score: {score}")
        
        # Security
        security_report_raw = validate_security_integrity(score, best_user)
        print(f"Security Report Raw: {security_report_raw}")
        security_report = json.loads(security_report_raw)
        
        access_granted = score > 0.70 and not security_report.get('is_anomaly', False)
        print(f"Access Granted: {access_granted}")
        
        # Explanation
        explanation = generate_explanation(score)
        print(f"Explanation: {explanation}")
        
        # Logging
        log_status = "SUCCESS" if access_granted else "DENIED"
        database.log_auth_attempt(
            best_user,
            float(score),
            log_status,
            security_report.get('risk_level', 'UNKNOWN'),
            explanation,
            security_report_raw
        )
        print("[SUCCESS] Login logic simulation completed without crashes.")

    except Exception as e:
        print(f"[CRASH] Simulation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    simulate_login()
