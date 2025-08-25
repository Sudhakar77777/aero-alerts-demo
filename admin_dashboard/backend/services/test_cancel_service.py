# services/test_cancel_service.py

import json
from fastapi import HTTPException
from utils.kafka import get_kafka_producer  # adjust this import to match your actual structure
from logger import logger  # or wherever your logger is defined


def inject_kafka_test_event(data: dict):
    """Sends a test cancellation message to Kafka, then closes the producer."""
    producer = None
    try:
        logger.info(f"Sending data to Kafka: {data}")
        producer = get_kafka_producer()

        future = producer.send("events", data)

        # Add delivery success/failure logs
        future.add_callback(lambda r: logger.info(f"[Kafka] Message delivered to {r.topic} [partition {r.partition}]"))
        future.add_errback(lambda e: logger.error(f"[Kafka] Delivery failed: {e}"))

        return {"status": "success", "message": "Test cancellation event injected."}
    except Exception as e:
        logger.exception("Kafka injection failed.")
        raise HTTPException(status_code=500, detail="Kafka injection failed.")
    finally:
        if producer is not None:
            producer.flush()
            producer.close()
            logger.info("Kafka producer closed.")
