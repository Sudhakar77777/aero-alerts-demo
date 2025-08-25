# notifier/senders.py
import os
import requests
import sendgrid
from logger import logger
from sendgrid.helpers.mail import Mail
import smtplib
from email.message import EmailMessage
from twilio.rest import Client as TwilioClient


# Load keys from env
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_FROM = os.getenv("TWILIO_WHATSAPP_FROM")
TWILIO_SMS_FROM = os.getenv("TWILIO_SMS_FROM")

sg_client = sendgrid.SendGridAPIClient(api_key=SENDGRID_API_KEY)
twilio_client = TwilioClient(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# Type aliases for clarity
Email = str
PhoneNumber = str
MessageContent = str


def send_email(to_email: str, subject: str, content: str) -> bool:
    try:
        logger.info("Begin sending email...")
        from_email = os.getenv("SMTP_FROM_EMAIL", "user-see@gmx.com").strip()
        smtp_server = os.getenv("SMTP_HOST", "smtp.gmx.com")
        smtp_port = int(os.getenv("SMTP_PORT", 587))
        smtp_user = os.getenv("SMTP_USERNAME", "user@gmx.com").strip()
        smtp_password = os.getenv("SMTP_PASSWORD", "passw0rd").strip().strip("'").strip('"')
        logger.info(f"SMTP_HOST: {smtp_server}, SMTP_PORT: {smtp_port}, SMTP_USERNAME: {smtp_user}")

        msg = EmailMessage()
        msg['From'] = from_email
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.set_content(content)

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()  # Upgrade to secure TLS
            server.login(smtp_user, smtp_password)
            server.send_message(msg)
        logger.info(f"Send email is successful.")
        return True

    except Exception as e:
        logger.error(f"Error sending email: {e}")
        return False


def send_email_sendgrid(to_email: Email, subject: str, content: MessageContent) -> bool:
    """Sends an email using SendGrid API."""
    try:
        logger.info("Sending email...")
        if not isinstance(to_email, str) or not to_email:  # Validate email
            logger.error("Invalid email: %s", to_email)
            return False
        message = Mail(from_email="alerts@aeroalert.com", to_emails=to_email,
                       subject=subject, plain_text_content=content)
        response = sg_client.send(message)
        if 200 <= response.status_code < 300:  # Check for successful response
            logger.info("Email sent successfully to %s", to_email)
            return True
        logger.error("Failed to send email to %s. Status Code: %d", to_email, response.status_code)
        return False
    except Exception as e:
        logger.exception("Error sending email to %s", to_email)
        return False


def send_whatsapp(to_number: str, message: str) -> bool:
    """Send a WhatsApp message using Meta WhatsApp Cloud API (direct, not Twilio)."""
    wa_api_url = os.getenv("WA_API_URL", "https://graph.facebook.com/v22.0")
    wa_phone_number = os.getenv("WA_PHONE_NUMBER_ID", "652000214657567")
    wa_access_token = os.getenv("WA_ACCESS_TOKEN", "EAAWhJj6nfMsBOxKp...")
    logger.info(f"WA_API_URL: {wa_api_url}, WA_PHONE_NUMBER_ID: {wa_phone_number}, WA_ACCESS_TOKEN: {wa_access_token}")

    url = f"{wa_api_url}/{wa_phone_number}/messages"
    headers = {
        "Authorization": f"Bearer {wa_access_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "text",
        "text": {
            "body": message
        }
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code == 200:
            logger.info("WhatsApp message sent to %s successfully", to_number)
            return True
        else:
            logger.error("Failed to send message: %s", response.text)
            return False
    except Exception as e:
        logger.exception("Error sending WhatsApp message to %s: %s", to_number, str(e))
        return False


def send_whatsapp_twilio(to_number: PhoneNumber, message: MessageContent) -> bool:
    """Sends a WhatsApp message using Twilio API."""
    try:
        logger.info("Sending watsapp message...")
        if not to_number.startswith("+"):  # Validate phone number format
            logger.error("Invalid phone number format: %s", to_number)
            return False
        msg = twilio_client.messages.create(
            body=message, from_=f"whatsapp:{TWILIO_WHATSAPP_FROM}", to=f"whatsapp:{to_number}")
        if msg.status in ("queued", "sent", "delivered"):  # Check status
            logger.info("WhatsApp message sent to %s", to_number)
            return True
        logger.error("Failed to send WhatsApp message to %s. Status: %s", to_number, msg.status)
        return False
    except Exception as e:
        logger.exception("Error sending WhatsApp message to %s", to_number)
        return False


def send_sms(to_number: PhoneNumber, message: MessageContent) -> bool:
    """Sends an SMS using Twilio API."""
    try:
        if not to_number.startswith("+"):  # Validate phone number format
            logger.error("Invalid phone number format: %s", to_number)
            return False
        msg = twilio_client.messages.create(body=message, from_=TWILIO_SMS_FROM, to=to_number)
        if msg.status in ("queued", "sent", "delivered"):  # Check status
            logger.info("SMS sent successfully to %s", to_number)
            return True
        logger.error("Failed to send SMS to %s. Status: %s", to_number, msg.status)
        return False
    except Exception as e:
        logger.exception("Error sending SMS to %s", to_number)
        return False
