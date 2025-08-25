import logging
import os
from shared.json_logger import setup_logger  # Use your shared logging utility

log_level = os.getenv("LOG_LEVEL", "INFO").upper()
log_path = os.getenv("LOG_FILE", "/app/logs/customer_inventory.log")

logger = setup_logger("customer_inventory", log_path, level=getattr(logging, log_level, logging.INFO))
logger.info(f"Log initialized with level={log_level}")
