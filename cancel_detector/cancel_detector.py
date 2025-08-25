import json
import logging
import os
import random
import redis
import sqlite3
import time
import threading
from datetime import datetime
from kafka import KafkaConsumer
from kafka.errors import NoBrokersAvailable
from typing import Dict
from wsgiref.simple_server import make_server
from zoneinfo import ZoneInfo
from shared.json_logger import setup_logger

# Setup logging
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
log_path = os.getenv("LOG_FILE", "/app/logs/cancel_detector.log")

# Final usable logger
logger = setup_logger(
    service_name="cancel_detector",
    log_file=log_path,
    level=getattr(logging, log_level, logging.INFO)
)

logger.info(f"Log initialized with level={log_level}")

# Function to initialize Redis connection


def init_redis() -> redis.Redis:
    try:
        r = redis.Redis(host='redis', port=6379, db=0)
        logger.info("Redis connected.")
        return r
    except redis.RedisError as e:
        logger.error(f"Error connecting to Redis: {e}")
        raise

# Function to initialize SQLite connection


def init_sqlite() -> sqlite3.Connection:
    try:
        db_path = os.getenv("DATABASE_PATH", "/app/db/cancel_log.db")
        logger.info(f"{db_path=}")
        conn = sqlite3.connect(db_path)
        logger.info("SQLite connected.")
        return conn
    except sqlite3.Error as e:
        logger.error(f"Error connecting to SQLite: {e}")
        raise

# Function to initialize Kafka Consumer


def init_kafka_consumer() -> KafkaConsumer:
    retries = 0
    while retries < 10:
        try:
            topic = os.getenv("KAFKA_TOPIC_NAME", "events")
            kafka_url = os.getenv('KAFKA_BROKER_URL', 'kafka:9092')
            logger.info(f"{topic=}, {kafka_url=}")
            consumer = KafkaConsumer(
                topic,
                bootstrap_servers=[kafka_url],
                group_id='cancel-detector',
                auto_offset_reset='earliest',
                enable_auto_commit=False,
            )
            logger.info("Kafka connected.")
            return consumer
        except NoBrokersAvailable:
            backoff_time = min(2 ** retries + random.random(), 60)  # Exponential backoff
            logger.error(f"Kafka not ready, retrying in {backoff_time}s...")
            time.sleep(backoff_time)
            retries += 1
    raise RuntimeError("Kafka not reachable after multiple attempts")


def epoch_to_utc_date(epoch_str: str) -> str | None:
    """Convert an epoch string to a UTC date string (YYYY-MM-DD)."""
    try:
        if not epoch_str.isdigit():
            raise ValueError(f"Epoch value is not numeric: '{epoch_str}'")
        epoch = int(epoch_str)
        dt = datetime.fromtimestamp(epoch, tz=ZoneInfo("UTC"))
        return dt.date().isoformat()
    except Exception as e:
        print(f"Error converting epoch '{epoch_str}' to date: {e}")
        return None


def epoch_to_utc_datetime_str(epoch_str: str) -> str | None:
    """Convert an epoch string to a UTC datetime string (YYYY-MM-DD HH:MM:SS) without timezone info."""
    try:
        if not epoch_str.isdigit():
            raise ValueError(f"Epoch value is not numeric: '{epoch_str}'")
        epoch = int(epoch_str)
        dt = datetime.fromtimestamp(epoch, tz=ZoneInfo("UTC"))
        return dt.strftime('%Y-%m-%d %H:%M:%S')  # Drop timezone info
    except Exception as e:
        print(f"Error converting epoch '{epoch_str}' to datetime string: {e}")
        return None


def parse_identity(fa_flight_id: str) -> str | None:
    """Extracts flight date from a FlightAware flight ID."""
    try:
        parts = fa_flight_id.split("-")
        if len(parts) < 2:
            raise ValueError("Invalid identity format: less than 2 parts")

        return epoch_to_utc_date(parts[1])

    except Exception as e:
        print(f"Error parsing identity '{fa_flight_id}': {e}")
        return None


def true_cancel_event(status: str, true_cancel: int) -> bool:
    # Note:
    # status ==> Single letter code for current flight status, can be S Scheduled, F Filed, A Active, Z Completed, or X Cancelled.
    # true_cancel ==> Set to 1 when a confirmed flight cancellation was received from the airline.
    # A value of 0 or lack of this field means that this is a presumed cancellation due to expiration or lack of data.
    logger.debug(f"true_cancel_event ==> {status=} & {true_cancel}")
    try:
        # Convert true_cancel to int if possible
        true_cancel_int = int(true_cancel)
    except (TypeError, ValueError):
        true_cancel_int = 0  # Treat invalid/missing input as not a true cancel
    return status == 'X' or true_cancel_int == 1

# Map event to database log fields, prioritizing 'cancelled' field


def map_event_to_log_fields(event: Dict[str, str | None]) -> Dict[str, str | None] | None:
    try:
        flight_id = event.get('id')
        flight_number = event.get('ident')
        logger.debug(f"{flight_id=} : {flight_number=}")
        flight_date = parse_identity(flight_id)
        origin = event.get('orig')
        destination = event.get('dest')
        _status = event.get('status')  # enum [ "S", "F", "A", "Z", "X"]
        _true_cancel = event.get('trueCancel')  # bool value - Key attribute for cancel use case
        reason = "Cancelled"
        # flifo, as we have subscribed now.  Could be others like - {"arrival", "cancellation", "departure", "flightplan", "onblock", "offblock", "extendedFlightInfo", "flifo"}
        source = event.get('type')
        cancelled_at = epoch_to_utc_datetime_str(event.get('pitr'))
        added_at = event.get('added') or datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        changed_at = event.get('changed')

        if not true_cancel_event(_status, _true_cancel):
            return None  # Event is not a cancellation

        logger.info(f"True cancel event, system need to act:: {_status=} & {_true_cancel}")
        return {
            'flight_id': flight_id,
            'flight_number': flight_number,
            'flight_date': flight_date,
            'origin': origin,
            'destination': destination,
            'reason': reason,
            'source': source,
            'cancelled_at': cancelled_at,
            'added_at': added_at,
            'changed_at': changed_at
        }
    except KeyError as e:
        logger.error(f"Missing key in event data: {e}")
        return None
    except Exception as e:
        logger.error(f"Error mapping event fields: {e}")
        return None

# Insert into the database


def insert_into_db(db_conn: sqlite3.Connection, log_fields: Dict[str, str | None]) -> None:
    try:
        cursor = db_conn.cursor()
        logger.info(f"Inserting or updating cancellation log for {log_fields['flight_id']}...")

        # Get current time for changed_at field update
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        cursor.execute("""
        INSERT INTO cancel_log (
            flight_id, flight_number, flight_date, origin, destination,
            reason, source, cancelled_at, added_at, changed_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(flight_number, flight_date) DO UPDATE SET
            reason=excluded.reason,
            source=excluded.source,
            cancelled_at=excluded.cancelled_at,
            changed_at=?
        """, (
            log_fields['flight_id'],
            log_fields['flight_number'],
            log_fields['flight_date'],
            log_fields['origin'],
            log_fields['destination'],
            log_fields['reason'],
            log_fields['source'],
            log_fields['cancelled_at'],
            log_fields['added_at'],
            log_fields['changed_at'],  # Initial value from the fields
            current_time  # Updated value for 'changed_at'
        ))
        db_conn.commit()
    except sqlite3.Error as e:
        logger.error(f"Error inserting into database: {e}")
    except Exception as e:
        logger.error(f"Unexpected error during DB insert: {e}")


# Send cancellation alert data to Redis
def send_to_redis(r: redis.Redis, log_fields: Dict[str, str | None]) -> None:
    try:
        logger.info(f"Sending cancellation alert {log_fields=} for flight {log_fields.get('flight_id', '')} to Redis.")

        # Sanitize: replace None with empty string for Redis
        payload = {
            'flight_id': log_fields.get('flight_id') or '',
            'flight_number': log_fields.get('flight_number') or '',
            'flight_date': log_fields.get('flight_date') or '',
            'origin': log_fields.get('origin') or '',
            'destination': log_fields.get('destination') or '',
            'reason': log_fields.get('reason') or '',
            'source': log_fields.get('source') or '',
            'cancelled_at': log_fields.get('cancelled_at') or '',
            'added_at': log_fields.get('added_at') or '',
            'changed_at': log_fields.get('changed_at') or ''
        }
        r.xadd('cancel_alerts', {"alert_data": json.dumps(payload)}, id='*')

    except redis.RedisError as e:
        logger.error(f"Error sending data to Redis: {e}")
    except Exception as e:
        logger.error(f"Unexpected error sending data to Redis: {e}")


# Process the event data and handle logging and alerting
def process_event(event: Dict[str, str | None], db_conn: sqlite3.Connection, r: redis.Redis) -> None:
    try:
        logger.debug(f"Processing event: {event}")

        log_fields = map_event_to_log_fields(event)
        if not log_fields:
            logger.debug(f"Skipping invalid event: {event}")
            return True  # Consider it processed to avoid retries

        # Cancellation criteria met
        insert_into_db(db_conn, log_fields)
        send_to_redis(r, log_fields)

        logger.info(f"Successfully processed cancellation event: {event['id']}")
        return True  # Event processed successfully

    except Exception as e:
        logger.error(f"Error processing event: {e}")
        return True  # Return True on failure to ignore


def start_metrics_server() -> None:
    def wsgi_app(environ, start_response):
        path = environ.get('PATH_INFO', '')

        if path == '/health':
            status = '200 OK'
            headers = [('Content-Type', 'application/json')]
            start_response(status, headers)
            return [b'{"status": "ok"}']

        else:
            status = '404 Not Found'
            headers = [('Content-Type', 'text/plain')]
            start_response(status, headers)
            return [b'Not Found']

    logger.info("Starting metrics and health server on port 8000...")
    try:
        httpd = make_server('', 8000, wsgi_app)
        httpd.serve_forever()
    except Exception as e:
        logger.error(f"Failed to start metrics/health server: {e}")


def consume_kafka(consumer: KafkaConsumer, db_conn: sqlite3.Connection, r: redis.Redis) -> None:
    for message in consumer:
        logger.debug(f"📥 Received raw event: {message.value}")
        event = None
        try:
            event = json.loads(message.value.decode("utf-8"))
            success = process_event(event, db_conn, r)
            if success:
                consumer.commit()

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Kafka message: {e}")
            logger.debug(f"Raw message: {message.value}")
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            if event:
                logger.debug(f"Failed event: {event}")


if __name__ == "__main__":
    try:
        # Initialize Redis, SQLite, Kafka consumer
        r = init_redis()
        db_conn = init_sqlite()
        consumer = init_kafka_consumer()

        # Start the metrics server in a separate thread
        threading.Thread(target=start_metrics_server, daemon=True).start()

        logger.info("Flight Event Processor started.")
        consume_kafka(consumer, db_conn, r)

    except Exception as e:
        logger.error(f"Error during application setup: {e}")
    finally:
        if db_conn:
            db_conn.close()
            logger.info("SQLite connection closed.")
