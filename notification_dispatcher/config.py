import os
from dotenv import load_dotenv

# Resolve .env path correctly no matter where script is run from
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
dotenv_path = os.path.join(BASE_DIR, ".env")
print(dotenv_path)
load_dotenv(dotenv_path)

print(".env loaded from:", dotenv_path)

USE_FAKE_SENDERS = os.getenv("USE_FAKE_SENDERS", "true").lower() == "true"
print("USE_FAKE_SENDERS =", USE_FAKE_SENDERS)

# Add others here later (SMTP credentials, API keys, etc.)
EMAIL_HOST = os.getenv("EMAIL_HOST")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", 587))
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
