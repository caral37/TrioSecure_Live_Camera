from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import secrets
import base64
import json
import cv2
from io import BytesIO
from PIL import Image
import numpy as np

# Import Modular Architecture
from src.auth.manager import AuthManager
from src.database.manager import initialize_database, get_all_users

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Initialize Auth Module (which handles Trio Verification, NLP, Security, etc.)
auth_module = AuthManager()
# Ensure database schema is ready
initialize_database()

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login_page'))
    return render_template('dashboard.html', username=session.get('username'))

def save_base64_image(data_url, path):
    try:
        header, encoded = data_url.split(",", 1)
        img = Image.open(BytesIO(base64.b64decode(encoded)))
        img.save(path)
        return True
    except Exception as e:
        print(f"Error saving image: {e}")
        return False

@app.route('/')
def home():
    return render_template('landing.html')

@app.route('/login_page')
def login_page():
    return render_template('login.html')

@app.route('/register_page')
def register_page():
    return render_template('register.html')

@app.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        if not data or 'image' not in data:
            return jsonify({"status": "error", "message": "No image data provided"}), 400
        
        username = data.get('username')
        email = data.get('email')
        role = data.get('role', 'user')
        if not username:
             return jsonify({"status": "error", "message": "Username is required"}), 400
        
        # Check for existence
        from database import check_user_exists
        exists, field = check_user_exists(username, email)
        if exists:
            return jsonify({"status": "error", "message": f"This {field} is already registered."}), 400
            
        if save_base64_image(data['image'], 'register.jpg'):
            # Delegate to Auth Module
            success, message = auth_module.register_user(username, email, 'register.jpg')
            if success:
                return jsonify({"status": "success", "message": message})
            else:
                return jsonify({"status": "error", "message": message}), 500
        else:
             return jsonify({"status": "error", "message": "Failed to process image"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        if not data or 'image' not in data:
            return jsonify({"status": "error", "message": "No image data provided"}), 400

        if save_base64_image(data['image'], 'login.jpg'):
            # Load frame for liveness/face_box logic
            frame = cv2.imread('login.jpg')
            # For simplicity in this web interface, we assume the whole image or use a detector
            # In a real app, face_box would come from the frontend or a detector here
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            face_box = None
            if len(faces) > 0:
                face_box = faces[0]

            # Delegate to Auth Module (Handles Trio Verification & NLP Explanation)
            result = auth_module.authenticate_user('login.jpg', frame, face_box)
            
            if result['access_granted']:
                session['username'] = result['user']
            
            return jsonify({
                "status": "success" if result['access_granted'] else "denied",
                "access_granted": result['access_granted'],
                "user": result['user'],
                "score": float(result.get('score', 0)),
                "explanation": result['explanation'],
                "message": "Welcome" if result['access_granted'] else "Access Denied"
            })
        else:
             return jsonify({"status": "error", "message": "Failed to process login image"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
