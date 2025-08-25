import time
import os
from datetime import datetime
from logger import logger
from typing import Tuple, Literal
import sqlite3

from notifier.senders import send_email, send_sms, send_whatsapp
from db.notification_log import get_queued_notifications, update_notification_status

MAX_RETRIES = 3
FAKE_MODE = os.getenv("USE_FAKE_SENDERS", "true") == "true"
CHANNELS: tuple[Literal["email", "sms", "whatsapp"], ...] = ("email", "sms", "whatsapp")

def compose_cancellation_message(row: sqlite3.Row) -> Tuple[str | None, str]:
    # Convert sqlite3.Row to a regular dictionary for easier handling
    row_dict = dict(row)

    # Log the row dictionary for debugging
    logger.info("Starting message composition for row: %s", row_dict)

    # Define required fields
    required_fields = [
        'first_name', 'last_name', 'flight_id', 'flight_date',
        'booking_id', 'pnr', 'channel', 'contact_value'
    ]

    # Check for missing fields
    for field in required_fields:
        if field not in row_dict or not row_dict[field].strip():  # Check if field is missing or empty
            logger.error("Missing or empty required field: %s", field)
            raise ValueError(f"Missing or empty required field: {field}")

    # Validate flight_date format (ISO 8601)
    try:
        datetime.fromisoformat(row_dict['flight_date'])
    except ValueError:
        logger.error("Invalid date format for flight_date: %s", row_dict['flight_date'])
        raise ValueError("Invalid flight_date format. Expected ISO 8601 format.")

    # Normalize data: Strip leading/trailing spaces and lowercase where applicable
    full_name = f"{row_dict['first_name'].strip()} {row_dict['last_name'].strip()}"
    contact_channel = row_dict['channel'].strip().lower()
    contact_value = row_dict['contact_value'].strip()
    flight_id = row_dict['flight_id']
    flight_date = row_dict['flight_date']
    booking_id = row_dict['booking_id']
    pnr = row_dict['pnr']

    logger.info("Composing cancellation message for booking ID %s, flight %s", booking_id, flight_id)

    # Static message components
    rebooking_info = "Please contact our support team to rebook your flight at your earliest convenience."
    refund_info = "If no action is taken within 48 hours, a full refund will be automatically processed to your original payment method."
    support_contact = "You can reach us via phone at 1-800-555-1234 or email at support@airline.com."

    # Compose the message body
    message = (
        f"Dear {full_name},\n\n"
        f"We regret to inform you that your flight {flight_id} scheduled for {flight_date} has been cancelled.\n\n"
        f"Booking ID: {booking_id}\n"
        f"PNR: {pnr}\n"
        f"Notification Channel: {contact_channel.capitalize()} ({contact_value})\n\n"
        f"{rebooking_info}\n"
        f"{refund_info}\n\n"
        f"{support_contact}\n\n"
        f"We apologize for the inconvenience and appreciate your understanding.\n\n"
        f"Best regards,\nAirline Customer Service"
    )

    subject = f"Flight Cancellation Notice - Booking {pnr}" if contact_channel == "email" else None
    logger.debug(f"Message composed successfully for booking ID {booking_id=} / {pnr=}")

    return subject, message


def send_notification(channel: str, contact: str, message: str, subject: str | None = None) -> bool:
    if FAKE_MODE:
        logger.info(f"[FAKE MODE] Would send {channel} to {contact}: {subject or ''} {message}")
    else:
        logger.info("Using Real API's to send notification.")

    if channel == "email":
        return send_email(contact, subject or "Notification", message)
    elif channel == "whatsapp":
        return send_whatsapp(contact, message)
    elif channel == "sms":
        return send_sms(contact, message)
    else:
        raise ValueError(f"Unsupported channel: {channel}")


def process_notifications() -> None:
    while True:
        time.sleep(2)

        # Fetch queued notifications from the database (already filtered for retry eligibility)
        rows = list(get_queued_notifications())
        if not rows:
            logger.debug("No queued notifications to process.")
            continue

        for row in rows:
            notif_id = row["id"]
            channel = row["channel"]
            contact = row["contact_value"]
            retry_count = row["retry_count"]

            # Skip notification if the channel is not valid
            if channel not in CHANNELS:
                logger.warning(f"Skipping notification {notif_id}: unknown channel '{channel}'")
                update_notification_status(notif_id, "FAILED", retry_count, f"Invalid channel: {channel}")
                continue

            logger.info(f"Processing #{notif_id} via {channel} to {contact}")

            try:
                # Compose the message for the notification
                subject, message = compose_cancellation_message(row)
                logger.info(f"Content for communication: {subject=} {message=}")

                # Send notification
                success = send_notification(channel, contact, message, subject)

                # Determine notification status based on success
                if success:
                    status = "SENT"
                    error_message = None
                else:
                    status = "RETRY"
                    error_message = "Delivery failed"

            except Exception as e:
                logger.exception(f"Exception during notification {notif_id}: {e}")
                status = "RETRY"
                error_message = str(e)

            # If retry count exceeds MAX_RETRIES, mark as FAILED
            if retry_count + 1 >= MAX_RETRIES and status == "RETRY":
                status = "FAILED"

            if status in ["RETRY", "FAILED"]:
                retry_count += 1

            # Update the notification status in the database
            update_notification_status(notif_id, status, retry_count, error_message)
