import smtplib
from email.message import EmailMessage
import ssl
from config import EMAIL_FROM, EMAIL_PASS

def send_alert(to, subject, message, image_path=None):
    print("📧 EMAIL TRIGGERED →", to)

    msg = EmailMessage()
    msg["From"] = EMAIL_FROM
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(message)

    if image_path:
        with open(image_path, "rb") as f:
            data = f.read()
        msg.add_attachment(
            data,
            maintype="image",
            subtype="jpeg",
            filename="intruder.jpg"
        )

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(EMAIL_FROM, EMAIL_PASS)
        server.send_message(msg)

    print("✅ EMAIL SENT")