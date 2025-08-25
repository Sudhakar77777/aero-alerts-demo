import json
import time
from typing import Any, Dict
from redis import Redis
from datetime import date
from logger import logger
from db.notification_log import insert_notification
from notifier.customers import get_bookings_by_flight

STREAM_NAME = "cancel_alerts"
GROUP_NAME = "dispatcher_group"
CONSUMER_NAME = "worker-1"


class NotificationDispatcher:
    def __init__(self) -> None:
        self.redis = Redis(host="redis", port=6379, decode_responses=True)

    def ensure_stream_group(self) -> None:
        if not self.redis.exists(STREAM_NAME):
            self.redis.xadd(STREAM_NAME, {"alert_data": "{}"})

        try:
            self.redis.xgroup_create(
                name=STREAM_NAME,
                groupname=GROUP_NAME,
                id="$",
                mkstream=True
            )
            logger.info(f"Stream group '{GROUP_NAME}' created on '{STREAM_NAME}'.")
        except Exception as e:
            if "BUSYGROUP" in str(e):
                logger.info(f"Stream group '{GROUP_NAME}' already exists.")
            else:
                logger.error(f"Error creating stream group: {e}")
                raise

    def handle_message(self, message_id: str, message: Dict[str, str]) -> None:
        """Handle incoming alert message for a flight cancellation."""
        logger.info(f"Received message ID={message_id}: {message}")

        raw_alert = message.get("alert_data")
        if not raw_alert:
            logger.warning("Missing 'alert_data'; skipping message.")
            return

        try:
            alert = json.loads(raw_alert)
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON in 'alert_data': {raw_alert}")
            return

        flight_id = alert.get("flight_number", "").strip()
        flight_date_str = alert.get("flight_date", "").strip()

        if not flight_id or not flight_date_str:
            logger.warning(f"Incomplete alert: flight_id='{flight_id}', flight_date='{flight_date_str}'")
            return

        try:
            flight_date = date.fromisoformat(flight_date_str)
        except ValueError:
            logger.error(f"Invalid date format in alert: {flight_date_str}")
            return

        logger.info(f"Processing notifications for flight {flight_id} on {flight_date}")

        page = 1
        while True:
            result = get_bookings_by_flight(flight_id, flight_date, page=page)
            bookings = result["data"]
            has_more = result["has_more"]

            if not bookings:
                logger.info(f"No customer bookings found on page {page} for flight {flight_id} on {flight_date}")
                break

            for booking in bookings:
                self.process_customer_notification(booking, flight_id, flight_date)

            if not has_more:
                break
            page += 1

        logger.info(f"Finished queuing notifications for flight {flight_id} on {flight_date}")

    def process_customer_notification(self, booking: Dict[str, Any], flight_id: str, flight_date: date) -> None:
        """Queue notifications based on available customer contact data."""
        logger.info(f"Customer Booking data received: {booking=}")
        booking_id = str(booking.get("booking_id", ""))
        pnr = booking.get("pnr", "")
        first_name = booking.get("first_name", "")
        last_name = booking.get("last_name", "")
        booking_created_at = booking.get("created_at", "")
        customer = booking.get("customer", {})
        email = customer.get("email", "")
        phone = customer.get("phone", "")
        whatsapp = customer.get("whatsapp", "")
        notify_via = customer.get("notify_via", [])
        # customer_created_at = customer.get("created_at", "")

        flight_date_str = flight_date.isoformat()

        # Primary notification channel
        if whatsapp:
            insert_notification(booking_id, pnr, first_name, last_name,
                                flight_id, flight_date_str, booking_created_at, "whatsapp", whatsapp)
            logger.info(f"Queued WhatsApp for customer booking_id={booking_id}")
        elif phone:
            insert_notification(booking_id, pnr, first_name, last_name, flight_id,
                                flight_date_str, booking_created_at, "sms", phone)
            logger.info(f"Queued SMS for customer booking_id={booking_id}")
        else:
            logger.info(f"No primary contact for booking_id={booking_id}, notify_via={notify_via}")

        # Secondary notification (email)
        if email:
            insert_notification(booking_id, pnr, first_name, last_name, flight_id,
                                flight_date_str, booking_created_at, "email", email)
            logger.info(f"Queued Email for customer booking_id={booking_id}")
        else:
            logger.info(f"No email for booking_id={booking_id}, notify_via={notify_via}")

    def run(self) -> None:
        self.ensure_stream_group()
        logger.info(f"Dispatcher running (stream: '{STREAM_NAME}', group: '{GROUP_NAME}')")

        while True:
            try:
                # First, check for old pending messages
                pending = self.redis.xpending_range(STREAM_NAME, GROUP_NAME, '-', '+', 10)
                for entry in pending:
                    message_id = entry['message_id']
                    owner = entry['consumer']
                    logger.info(f"Recovering pending message {message_id} owned by {owner}")
                    messages = self.redis.xrange(STREAM_NAME, min=message_id, max=message_id)
                    for _, message in messages:
                        try:
                            self.handle_message(message_id, message)
                        except Exception as e:
                            logger.exception(f"Error handling recovered message {message_id}: {e}")
                        finally:
                            self.redis.xack(STREAM_NAME, GROUP_NAME, message_id)

                # Then, read new messages (">")
                response = self.redis.xreadgroup(
                    groupname=GROUP_NAME,
                    consumername=CONSUMER_NAME,
                    streams={STREAM_NAME: '>'},
                    count=10,
                    block=5000
                )
                if not response:
                    logger.info("No new messages in stream.")
                    continue

                for stream, messages in response:
                    for message_id, message in messages:
                        try:
                            self.handle_message(message_id, message)
                            logger.info(f"Handled message {message_id=}, now will ack it!")
                        except Exception as e:
                            logger.exception(f"Error handling new message {message_id}: {e}")
                        finally:
                            self.redis.xack(STREAM_NAME, GROUP_NAME, message_id)
                            self.redis.xdel(STREAM_NAME, message_id)

            except Exception as e:
                logger.exception(f"Error in dispatcher loop: {e}")
                time.sleep(5)
