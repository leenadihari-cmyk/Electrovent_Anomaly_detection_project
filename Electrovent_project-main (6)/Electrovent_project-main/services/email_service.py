import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

# Email Configuration (Gmail)
EMAIL = os.getenv("GMAIL_EMAIL", "your_email@gmail.com")
APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "your_app_password")

# SMS Configuration (Twilio)
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_PHONE_FROM = os.getenv("TWILIO_PHONE_FROM", "+1234567890")
TWILIO_PHONE_TO = os.getenv("TWILIO_PHONE_TO", "+1234567890")

# Alert Recipients
ALERT_EMAIL = os.getenv("ALERT_EMAIL", EMAIL)
ALERT_PHONE = TWILIO_PHONE_TO

def send_email(subject, body, recipient_email=None):
    """Send email alert"""
    if not recipient_email:
        recipient_email = ALERT_EMAIL
    
    if not EMAIL or not APP_PASSWORD or EMAIL == "your_email@gmail.com":
        print(f"[EMAIL ALERT] {subject}: {body}")
        print("⚠️  Email not configured. Set GMAIL_EMAIL and GMAIL_APP_PASSWORD")
        return False
    
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL
        msg['To'] = recipient_email
        msg['Subject'] = subject
        
        msg.attach(MIMEText(body, 'html'))
        
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL, APP_PASSWORD)
        server.sendmail(EMAIL, recipient_email, msg.as_string())
        server.quit()
        
        print(f"✓ Email sent: {subject}")
        return True
    
    except Exception as e:
        print(f"✗ Email failed: {e}")
        return False


def send_sms(message, phone_number=None):
    """Send SMS alert using Twilio"""
    if not phone_number:
        phone_number = ALERT_PHONE
    
    # If Twilio not configured, fall back to email
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
        print(f"[SMS ALERT] {message}")
        print("⚠️  SMS not configured. Install Twilio: pip install twilio")
        return False
    
    try:
        from twilio.rest import Client
        
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        message_obj = client.messages.create(
            body=message,
            from_=TWILIO_PHONE_FROM,
            to=phone_number
        )
        
        print(f"✓ SMS sent: {message_obj.sid}")
        return True
    
    except ImportError:
        print("⚠️  Twilio not installed. Run: pip install twilio")
        return False
    except Exception as e:
        print(f"✗ SMS failed: {e}")
        return False


def send_anomaly_alert(motor_name, anomaly_type, severity, timestamp):
    """Send alert for detected anomaly"""
    subject = f"🚨 {severity.upper()} ALERT - {motor_name}: {anomaly_type}"
    
    body = f"""
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h2 style="color: {'red' if severity == 'HIGH' else 'orange'};">
                ⚠️ Motor Alert - {severity}
            </h2>
            <p><strong>Motor:</strong> {motor_name}</p>
            <p><strong>Issue:</strong> {anomaly_type}</p>
            <p><strong>Severity:</strong> <span style="color: {'red' if severity == 'HIGH' else 'orange'}; font-weight: bold;">{severity}</span></p>
            <p><strong>Detected:</strong> {timestamp}</p>
            <hr>
            <p>Please take immediate action. Log in to the dashboard for more details.</p>
            <p style="color: #666; font-size: 12px;">
                This is an automated alert from MotorGuard Monitoring System.
            </p>
        </body>
    </html>
    """
    
    # Send email
    send_email(subject, body)
    
    # Send SMS for HIGH severity
    if severity == "HIGH":
        sms_msg = f"CRITICAL: {motor_name} - {anomaly_type} detected! Check dashboard immediately."
        send_sms(sms_msg)


def send_maintenance_alert(motor_name, maintenance_type):
    """Send maintenance recommendation alert"""
    subject = f"📋 Maintenance Recommended - {motor_name}"
    
    body = f"""
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h2 style="color: #0066cc;">Maintenance Recommended</h2>
            <p><strong>Motor:</strong> {motor_name}</p>
            <p><strong>Type:</strong> {maintenance_type}</p>
            <hr>
            <p>Please schedule maintenance at your earliest convenience.</p>
            <p style="color: #666; font-size: 12px;">
                This is an automated alert from MotorGuard Monitoring System.
            </p>
        </body>
    </html>
    """
    
    send_email(subject, body)


def send_test_alert(recipient_email=None):
    """Send test alert to verify configuration"""
    test_body = """
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h2>✓ Test Alert Successful</h2>
            <p>Email alerts are working correctly!</p>
            <p>Configure the following to enable all features:</p>
            <ul>
                <li><strong>SMS:</strong> Install Twilio and set TWILIO_* environment variables</li>
                <li><strong>Email:</strong> Gmail App Password configured</li>
                <li><strong>Alert Recipients:</strong> Set ALERT_EMAIL and ALERT_PHONE</li>
            </ul>
        </body>
    </html>
    """
    
    return send_email("Test Alert - MotorGuard", test_body, recipient_email)
