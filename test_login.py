import requests
import base64
import json
import os

# Read register.jpg and encode it
try:
    with open('register.jpg', 'rb') as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
    
    # Prefix required by save_base64_image
    data_url = f"data:image/jpeg;base64,{encoded_string}"

    # Send request
    payload = {'image': data_url}
    headers = {'Content-Type': 'application/json'}
    
    print("Sending login request...")
    response = requests.post('http://127.0.0.1:5000/login', json=payload, headers=headers)
    
    print(f"Status Code: {response.status_code}")
    print("Response JSON:")
    print(json.dumps(response.json(), indent=2))

except Exception as e:
    print(f"Error: {e}")
