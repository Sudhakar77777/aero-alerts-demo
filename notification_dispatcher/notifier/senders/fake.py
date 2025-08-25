# notifier/senders/fake.py
import time
import random
from logger import logger


def fake_send(label, to, message):
    logger.debug(f"[FAKE SEND] {label} to {to}: {message}")
    time.sleep(0.1)  # simulate network delay
    return random.random() < 0.6  # 90% success rate


def send_email(to_email, subject, content):
    return fake_send("EMAIL", to_email, f"{subject}: {content}")


def send_whatsapp(to_number, message):
    return fake_send("WHATSAPP", to_number, message)


def send_sms(to_number, message):
    return fake_send("SMS", to_number, message)
