import os
import random
import base64
import json

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

def get_simulated_explanation(score):
    percentage = int(score * 100)
    
    if score > 0.85:
        templates = [
            f"CRITICAL MATCH {percentage}%: Identity confirmed. Welcome back, Commander.",
            f"ACCESS GRANTED: DNA-sequence equivalent match ({percentage}%). Systems online.",
            f"AUTHORIZED: Biometric signature verified with {percentage}% precision. Disengaging locks.",
            f"IDENTITY VERIFIED: Neural link established. Match rate {percentage}%. You may proceed."
        ]
    elif score > 0.75:
        templates = [
            f"POSITIVE MATCH {percentage}%: Facial structure aligned. Welcome, user.",
            f"ACCESS GRANTED: Biometric variance within acceptable parameters ({percentage}%).",
            f"VERIFICATION COMPLETE: Identity confirmed at {percentage}%. Logging entry.",
            f"MATCH FOUND: Subject identified. Confidence level {percentage}%. Security disabled."
        ]
    elif score > 0.6:
        templates = [
            f"PARTIAL MATCH {percentage}%: Caution. Biometric confidence low. Additional verification required.",
            f"WARNING: Identity ambiguous ({percentage}%). Please improve lighting conditions.",
            f"ANALYSIS INCONCLUSIVE: Similarity score {percentage}% below optimal threshold.",
            f"SECURITY ALERT: Partial face detected. Match confidence {percentage}%. Access restricted."
        ]
    elif score > 0.3:
        templates = [
            f"MISMATCH: Biometric signature mismatch. Access Denied.",
            f"ACCESS DENIED: Unauthorized entity detected. Security protocols engaged.",
            f"IDENTIFICATION FAILED: Subject unknown. Match score {percentage}%.",
            f"SECURITY BLOCK: Face not recognized. Please step away from the terminal."
        ]
    else:
        templates = [
            "NO MATCH: No human face detected. Sensors idle.",
            "SYSTEM STANDBY: Waiting for valid biometric input.",
            "ERROR: Subject out of range or obscured. Adjust position.",
            "SCAN FAILED: No biometric data received."
        ]
        
    return random.choice(templates)

def generate_explanation(score):
    api_key = os.environ.get("OPENAI_API_KEY")
    
    # Use real LLM if key exists
    if api_key and OpenAI:
        try:
            client = OpenAI(api_key=api_key)
            context = "Access Denied"
            if score > 0.75:
                context = "Access Granted"
                
            prompt = (
                f"You are a futuristic AI security system like JAVA or FRIDAY. "
                f"A user is attempting to login. The biometric match score is {int(score * 100)}%. "
                f"The result is {context}. "
                f"Generate a short, cool, one-sentence status update to display on the screen. "
                f"Do not mention the score number directly, just the analysis. "
                f"Use technical, sci-fi terminology."
            )

            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a high-tech security AI."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=60,
                temperature=0.8
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"LLM Error: {e}")
            # Fall through to simulation
    
    # Fallback to Simulated AI
    return get_simulated_explanation(score)

def generate_email_content(username):
    """
    Generates a futuristic security alert or welcome message for an email.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    
    if api_key and OpenAI:
        try:
            client = OpenAI(api_key=api_key)
            prompt = (
                f"You are a futuristic security AI. A user named {username} just logged in successfully "
                f"via biometric scan. Generate a short, professional, and high-tech security briefing "
                f"for a notification email. Focus on system status and readiness. "
                f"Keep it to 2-3 short sentences. Use a tone like JAVA or FRIDAY."
            )

            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a high-tech security AI."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=100,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"LLM Email Content Error: {e}")

    # Simulation fallback
    templates = [
        f"Identity {username} verified. All neural subsystems synchronized. Terminal session initiated successfully.",
        f"Security perimeter established for subject {username}. Biometric data archived. System awaiting further instructions.",
        f"Welcome back, {username}. Biometric signature match confirmed. Your personal workspace environment is being deployed.",
        f"Unauthorized attempts neutralized. Access granted to {username} at {random.randint(10, 99)}% confidence. Monitoring active."
    ]
    return random.choice(templates)

def validate_security_integrity(score, username):
    """
    P4/P5: LLM Adversarial Detection
    Uses LLM to analyze if the authentication attempt has anomalies.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    
    if api_key and OpenAI:
        try:
            client = OpenAI(api_key=api_key)
            prompt = (
                f"Perform a security anomaly analysis for a biometric login attempt. "
                f"Subject: {username}. Match Score: {int(score * 100)}%. "
                f"Analyze if this score suggests a potential spoofing attempt or sensor anomaly. "
                f"If the score is between 60% and 75%, it might be a risk. "
                f"Return a JSON-like string: {{\"risk_level\": \"LOW/MEDIUM/HIGH\", \"observation\": \"...\", \"is_anomaly\": true/false}}"
            )

            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a cyber-security anomaly detection AI."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=100,
                temperature=0.3
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Security Validation Error: {e}")

    if score < 0.75 and score > 0.60:
        return '{"risk_level": "MEDIUM", "observation": "Biometric variance suggests possible spoofing. WARNING: Identity ambiguous (72%). Please improve lighting conditions.", "is_anomaly": false}'
    return '{"risk_level": "LOW", "observation": "Normal biometric signature.", "is_anomaly": false}'

def generate_biometric_analysis(face_score, iris_score):
    """
    P7: Advanced NLP Analysis
    Performs a deep technical analysis of face and iris matching.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    
    if api_key and OpenAI:
        try:
            client = OpenAI(api_key=api_key)
            prompt = (
                f"Analyze this biometric verification event: "
                f"Facial Recognition Score: {int(face_score * 100)}%, "
                f"Iris Pattern Match: {int(iris_score * 100)}%. "
                f"Provide a technical, multi-layered explanation using NLP best practices. "
                f"Break it down into: "
                f"1. Structural alignment (Face) "
                f"2. Texture/Pattern variance (Iris) "
                f"3. Final security conclusion. "
                f"Keep it professional, high-tech, and concise (max 80 words)."
            )

            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a biometric data scientist and security AI."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.4
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Biometric Analysis Error: {e}")

    # Simulation fallback
    face_status = "aligned" if face_score > 0.75 else "partially obscured"
    iris_status = "pattern sequence valid" if iris_score > 0.8 else "lower texture resolution"
    
    analysis = (
        f"ANALYSIS REPORT: Multi-modal fusion complete. "
        f"Facial morphology is {face_status} ({int(face_score*100)}%). "
        f"Retinal/Iris texture verification shows {iris_status} ({int(iris_score*100)}%). "
        f"Security integrity verified via dual-check protocol."
    )
    return analysis
def analyze_biometric_image(image_path):
    """
    P10: LLM Vision Integration
    Analyzes an image for liveness and spoofing using OpenAI Vision API.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key or not OpenAI:
        return {"risk_level": "UNKNOWN", "is_spoof": False, "reason": "No API Key"}

    def encode_image_base64(path):
        with open(path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    try:
        base64_image = encode_image_base64(image_path)
        client = OpenAI(api_key=api_key)
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a cyber-security vision expert. Your task is to detect biometric spoofing."
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Analyze this biometric capture. Is it a real person in front of a camera, or a spoof (photo, screen, mask)? Return JSON: {\"is_spoof\": bool, \"risk_level\": \"LOW/MEDIUM/HIGH\", \"reason\": \"string\"}"},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=200,
            response_format={ "type": "json_object" }
        )
        
        result = json.loads(response.choices[0].message.content)
        return result
    except Exception as e:
        print(f"Vision API Error: {e}")
        return {"risk_level": "ERROR", "is_spoof": False, "reason": str(e)}
