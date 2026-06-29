import logging
import sys
import json
import time
from typing import Any, Dict

# Set up standard logging level
logging.basicConfig(level=logging.INFO)

class StructuredFormatter(logging.Formatter):
    """
    Format logs as JSON or clean text with key-value fields.
    For production, JSON logging is preferred. For local, structured log fields.
    """
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Merge extra fields if present
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            log_data.update(record.extra)
            
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
            
        return json.dumps(log_data)

def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # Avoid duplicate handlers if already added
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        # Use simple structured formatter
        formatter = StructuredFormatter("%(asctime)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = False
        
    return logger

# Global utility for logging operational latency
class log_latency:
    def __init__(self, logger: logging.Logger, operation: str, extra: Dict[str, Any] = None):
        self.logger = logger
        self.operation = operation
        self.extra = extra or {}
        self.start_time = None

    def __enter__(self):
        self.start_time = time.time()
        self.logger.info(f"Starting operation: {self.operation}", extra={"extra": {**self.extra, "status": "started"}})
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        latency_ms = int((time.time() - self.start_time) * 1000)
        if exc_type is not None:
            self.logger.error(
                f"Failed operation: {self.operation} in {latency_ms}ms",
                extra={"extra": {**self.extra, "status": "failed", "latency_ms": latency_ms, "error": str(exc_val)}}
            )
        else:
            self.logger.info(
                f"Completed operation: {self.operation} in {latency_ms}ms",
                extra={"extra": {**self.extra, "status": "completed", "latency_ms": latency_ms}}
            )
