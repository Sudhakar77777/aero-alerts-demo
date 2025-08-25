# shared/json_logger.py
import logging
import json
from datetime import datetime


class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "service": getattr(record, "service", "unknown"),
            "thread": record.threadName,
            "message": record.getMessage()
        }
        return json.dumps(log_record)

    def formatTime(self, record, datefmt=None):
        return datetime.fromtimestamp(record.created).isoformat()


def setup_logger(service_name: str, log_file: str, level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(service_name)
    logger.setLevel(level)
    logger.propagate = False  # Prevent double logging

    if logger.hasHandlers():
        return logger  # Already set up

    formatter = JsonFormatter()

    # FileHandler with immediate flushing
    class FlushFileHandler(logging.FileHandler):
        def emit(self, record):
            super().emit(record)
            self.flush()

    file_handler = FlushFileHandler(log_file)
    file_handler.setFormatter(formatter)
    file_handler.addFilter(lambda r: setattr(r, "service", service_name) or True)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    stream_handler.addFilter(lambda r: setattr(r, "service", service_name) or True)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    return logger
