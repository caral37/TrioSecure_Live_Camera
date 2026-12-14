import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr
import os

def send_access_notification(user_email, username, llm_message):
    """
    Sends an access notification email to the user.
    If SMTP credentials are not found in environment variables, it logs to console.
    """
    smtp_host = os.environ.get("SMTP_HOST", "smtp.gmail.com").strip()
    smtp_port = os.environ.get("SMTP_PORT", "587").strip()
    # Read SMTP credentials from environment variables
    smtp_user = os.environ.get("SMTP_USER", "").strip()
    smtp_pass = os.environ.get("SMTP_PASS", "").strip()
    
    # Clean non-breaking spaces (\xa0) if they were accidentally pasted
    smtp_user = smtp_user.replace('\xa0', ' ')
    smtp_pass = smtp_pass.replace('\xa0', '') # Usually passwords shouldn't have any spaces
    
    subject = f"SECURE ACCESS ALERT: {username}"
    
    body = f"""
SYSTEM NOTIFICATION
-------------------
Subject: Biometric Authentication Success
Identity: {username}
Status: Access Granted

LLM ANALYSIS:
{llm_message}

This is an automated security alert from TrioSecure Live Camera System.
"""

    if not all([smtp_host, smtp_user, smtp_pass]):
        print("\n" + "!"*60)
        print("NOTICE: EMAIL NOTIFICATION IS IN MOCK MODE")
        print("To send REAL emails, set these environment variables:")
        print("  - SMTP_HOST (e.g., smtp.gmail.com)")
        print("  - SMTP_USER (your-email@gmail.com)")
        print("  - SMTP_PASS (your-app-password)")
        print("-" * 60)
        print(f"SIMULATED EMAIL TO: {user_email}")
        print(f"SUBJECT: {subject}")
        print("-" * 20)
        print(body.strip())
        print("!"*60 + "\n")
        return True

    try:
        msg = MIMEMultipart()
        msg['From'] = formataddr(("TrioSecure", smtp_user))
        msg['To'] = user_email
        msg['Subject'] = subject
        
        msg.attach(MIMEText(body, 'plain', 'utf-8'))
        
        server = smtplib.SMTP(smtp_host, int(smtp_port))
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)
        server.quit()
        
        print(f"Email successfully sent to {user_email}")
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False
