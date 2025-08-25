import sqlite3
import logging
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Generator

# Set up logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s][%(threadName)s] %(message)s")
logger = logging.getLogger(__name__)

# Retry time intervals in seconds (for retry counts)
RETRY_TIMES = {
    1: 60,    # 1 minute
    2: 300,   # 5 minutes
    3: 900    # 15 minutes
}

DATABASE_PATH = Path("/app/db/notification_log.db")

# Ensure database path exists
if not DATABASE_PATH.parent.exists():
    raise FileNotFoundError(f"The database directory {DATABASE_PATH.parent} does not exist.")


def init_db() -> None:
    """
    Initialize the database by executing the schema script.
    This function ensures that the schema is set up correctly.
    """
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            logger.info("Initializing database...")
            with open(Path(__file__).parent / "schema.sql") as f:
                conn.executescript(f.read())
            logger.info("Database initialized successfully.")
    except sqlite3.Error as e:
        logger.error(f"Database initialization failed: {e}")
        raise


def validate_input(value: str | None, value_name: str, expected_type: type) -> bool:
    """
    Validates inputs to ensure they are not empty and are of the correct type.
    """
    if value is None:
        logger.error(f"{value_name} cannot be None.")
        return False
    if not isinstance(value, expected_type):
        logger.error(f"{value_name} should be of type {expected_type.__name__}.")
        return False
    if isinstance(value, str) and not value.strip():
        logger.error(f"{value_name} cannot be an empty string.")
        return False
    return True


def insert_notification(booking_id: str, pnr: str, first_name: str, last_name: str, flight_id: str,
                        flight_date: str, booking_created_at: str, channel: str, contact_value: str, retry_count: int = 0) -> None:
    """
    Insert a new notification into the notification_log table. This function checks for input validity
    and ensures that only valid data is inserted.
    """
    # Validate inputs
    if not all([
        validate_input(booking_id, "booking_id", str),
        validate_input(pnr, "pnr", str),
        validate_input(first_name, "first_name", str),
        validate_input(last_name, "last_name", str),
        validate_input(flight_id, "flight_id", str),
        validate_input(flight_date, "flight_date", str),
        validate_input(booking_created_at, "booking_created_at", str),
        validate_input(channel, "channel", str),
        validate_input(contact_value, "contact_value", str),
    ]):
        logger.error("Validation failed. Notification not inserted.")
        return

    # Calculate retry_time based on the retry count
    retry_time = None
    if retry_count > 0:
        # Default to 1 min if no match
        retry_time = datetime.now(timezone.utc) + timedelta(seconds=RETRY_TIMES.get(retry_count, 60))

    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            logger.info(f"Inserting notification for booking_id={booking_id} into the database...")

            conn.execute("""
                INSERT OR IGNORE INTO notification_log (
                    booking_id, pnr, first_name, last_name, flight_id, flight_date,
                    channel, contact_value, status, retry_count, timestamp, retry_time
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'QUEUED', ?, ?, ?)
            """, (
                booking_id, pnr, first_name, last_name, flight_id, flight_date,
                channel, contact_value,
                retry_count, datetime.now(timezone.utc).isoformat(),
                retry_time
            ))
            conn.commit()
            logger.info(f"Notification inserted successfully for booking_id={booking_id}.")

    except sqlite3.Error as e:
        logger.error(f"Failed to insert notification for booking_id={booking_id}: {e}")
        raise


def update_notification_status(notif_id: int, status: str, retry_count: int, error_message: str | None) -> None:
    # Calculate retry_time based on the retry count
    retry_time = None
    if status == "RETRY":
        # Default to 1 min if no match
        retry_time = datetime.now(timezone.utc) + timedelta(seconds=RETRY_TIMES.get(retry_count, 60))
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            conn.execute("""
                UPDATE notification_log
                SET status = ?, retry_count = ?, timestamp = ?, retry_time = ?, error_message = ?
                WHERE id = ?
            """, (
                status,
                retry_count,
                datetime.now(timezone.utc).isoformat(),
                retry_time,
                error_message,
                notif_id
            ))
            conn.commit()
            logger.info(
                f"Notification {notif_id} updated with status {status}, retry_count {retry_count}, and retry_time {retry_time}.")
    except sqlite3.Error as e:
        logger.error(f"Database update error for notification {notif_id}: {e}")


def get_queued_notifications(limit: int = 10) -> Generator[sqlite3.Row, None, None]:
    logger.info("Attempting to get queued notification list.")
    try:
        with sqlite3.connect(DATABASE_PATH) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT *
                FROM notification_log AS n1
                WHERE status IN ('QUEUED', 'RETRY')
                  AND NOT EXISTS (
                      SELECT 1 FROM notification_log AS n2
                      WHERE n2.booking_id = n1.booking_id
                        AND n2.flight_id = n1.flight_id
                        AND n2.channel = n1.channel
                        AND n2.retry_count > n1.retry_count
                  )
                  AND (
                      retry_time IS NULL OR
                      datetime(retry_time) <= datetime('now')
                  )
                ORDER BY retry_count DESC
                LIMIT ?
            """, (limit,))
            for row in cursor:
                yield row
    except sqlite3.Error as e:
        logger.error(f"Database fetch error: {e}")


# Example usage
if __name__ == "__main__":
    try:
        init_db()  # Initialize DB
        # Example insert
        insert_notification(
            booking_id="12345", pnr="XYZ123", first_name="John", last_name="Doe",
            flight_id="ABC1111-1578119400-schedule-0000", flight_date="2020-01-04",
            channel="whatsapp", contact_value="whatsapp-9876543210"
        )
    except Exception as e:
        logger.error(f"Error in DB operations: {e}")
