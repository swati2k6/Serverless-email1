import os
import json
import smtplib
from email.mime.text import MIMEText
from email.utils import formataddr
import ssl
import requests

def send_email(event, context):
    try:
        body = json.loads(event.get("body", "{}"))
        receiver_email = body.get("receiver_email")
        subject = body.get("subject")
        body_text = body.get("body_text")

        # Validate input
        if not receiver_email or "@" not in receiver_email:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Invalid receiver email"})
            }

        use_ethereal = os.getenv("USE_ETHEREAL", "false").lower() == "true"

        if use_ethereal:
            # Dynamically create an Ethereal test account
            r = requests.post("https://api.nodemailer.com/user")
            if r.status_code != 200:
                raise Exception("Failed to create Ethereal account")
            account = r.json()

            smtp_host = "smtp.ethereal.email"
            smtp_port = 587
            smtp_user = account["user"]
            smtp_pass = account["pass"]

        else:
            # Real SMTP config from env vars
            smtp_host = os.getenv("SMTP_HOST")
            smtp_port = int(os.getenv("SMTP_PORT", "587"))
            smtp_user = os.getenv("SMTP_USER")
            smtp_pass = os.getenv("SMTP_PASS")

        # Build the email
        msg = MIMEText(body_text, "plain")
        msg["From"] = formataddr((os.getenv("SENDER_NAME", "App"), os.getenv("SENDER_EMAIL", smtp_user)))
        msg["To"] = receiver_email
        msg["Subject"] = subject

        # Send email
        context_ssl = ssl.create_default_context()
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls(context=context_ssl)
            server.login(smtp_user, smtp_pass)
            server.sendmail(msg["From"], [receiver_email], msg.as_string())

        response_body = {
            "message": "Email sent successfully"
        }

        # Add preview URL if Ethereal
        if use_ethereal:
            response_body["previewUrl"] = account["web"] + "/messages"

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(response_body)
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Failed to send email", "details": str(e)})
        }
