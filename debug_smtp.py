import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def debug_smtp():
    host = os.environ.get("SMTP_HOST", "smtp.gmail.com").strip()
    user = os.environ.get("SMTP_USER", "").strip().replace('\xa0', ' ')
    password = os.environ.get("SMTP_PASS", "").strip().replace('\xa0', '')
    
    print("--- SMTP Debugger ---")
    print(f"Host: {host}")
    print(f"User: {user}")
    print(f"Password set: {'Yes' if password else 'No'}")
    
    if not user or not password:
        print("\nERROR: Missing SMTP_USER or SMTP_PASS environment variables.")
        return

    try:
        print("\nConnecting to server...")
        server = smtplib.SMTP(host, 587)
        server.starttls()
        
        print("Attempting login...")
        server.login(user, password)
        
        print("Login Success! Sending test email...")
        msg = MIMEMultipart()
        msg['From'] = user
        msg['To'] = user
        msg['Subject'] = "TrioSecure SMTP Test"
        msg.attach(MIMEText("If you are reading this, your App Password is working correctly!", 'plain', 'utf-8'))
        
        server.send_message(msg)
        server.quit()
        print("\nSUCCESS: Test email sent to yourself. Your configuration is correct!")
        
    except Exception as e:
        print(f"\nFAILED: {str(e)}")
        if "535" in str(e):
            print("\nSUGGESTION: This is a login error. Triple-check that you are using a 16-character GOOGLE APP PASSWORD, not your regular Gmail password.")

if __name__ == "__main__":
    debug_smtp()
