# notifier/senders/__init__.py
from config import USE_FAKE_SENDERS

if USE_FAKE_SENDERS:
    from .fake import send_email, send_sms, send_whatsapp
else:
    from .real import send_email, send_sms, send_whatsapp
