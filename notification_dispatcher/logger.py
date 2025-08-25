import logging
import os
from shared.json_logger import setup_logger

# Setup logging
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
log_path = os.getenv("LOG_FILE", "/app/logs/notification_dispatcher.log")

# Final usable logger
logger = setup_logger(
    service_name="notification_dispatcher",
    log_file=log_path,
    level=getattr(logging, log_level, logging.INFO)
)

logger.info(f"Log initialized with level={log_level}")
