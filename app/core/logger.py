import json
import logging
import socket
import sys
import time
from datetime import datetime, timezone

import structlog
import structlog.stdlib

from app.core.config import settings

APPLICATION_LOG_TYPE = "APPLICATION"


def _standard_payload(record):
    timestamp = datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat()
    payload = {
        "event": record.getMessage(),
        "logger": record.name,
        "log_type": APPLICATION_LOG_TYPE,
        "level": record.levelname.lower(),
        "timestamp": timestamp,
    }
    if record.exc_info:
        payload["exception"] = logging.Formatter().formatException(record.exc_info)
    return timestamp, payload


class ReadableJsonFormatter(logging.Formatter):
    def format(self, record):
        message = record.getMessage()
        if message.startswith("====="):
            return message

        timestamp, payload = _standard_payload(record)
        level = record.levelname
        event = record.name
        heading = f"===== {timestamp} | {level} | {event} ====="
        return f"{heading}\n{json.dumps(payload, default=str)}"


class JsonLineFormatter(logging.Formatter):
    def format(self, record):
        message = record.getMessage()
        if message.startswith("====="):
            return message.rsplit("\n", 1)[-1]

        _, payload = _standard_payload(record)
        return json.dumps(payload, default=str)


class JsonLineTcpHandler(logging.Handler):
    def __init__(
        self,
        host: str,
        port: int,
        timeout: float = 1.0,
        retry_interval: float = 5.0,
    ):
        super().__init__()
        self.host = host
        self.port = port
        self.timeout = timeout
        self.retry_interval = retry_interval
        self.next_retry_at = 0.0
        self.sock = None

    def emit(self, record):
        try:
            payload = f"{self.format(record)}\n".encode("utf-8")
            if self.sock is None:
                if time.monotonic() < self.next_retry_at:
                    return
                self.sock = socket.create_connection(
                    (self.host, self.port),
                    timeout=self.timeout,
                )
            self.sock.sendall(payload)
        except OSError:
            self.next_retry_at = time.monotonic() + self.retry_interval
            self._close_socket()
        except Exception:
            self.handleError(record)

    def _close_socket(self):
        if self.sock is not None:
            try:
                self.sock.close()
            finally:
                self.sock = None

    def close(self):
        self._close_socket()
        super().close()


def render_log_entry(_, __, event_dict):
    event_dict.setdefault("log_type", APPLICATION_LOG_TYPE)
    timestamp = event_dict.get("timestamp", "-")
    level = str(event_dict.get("level", "info")).upper()
    event = event_dict.get("event", "log")
    log_type = event_dict.get("log_type")
    method = event_dict.get("method")
    path = event_dict.get("path")
    endpoint = f"{method} {path}" if method and path else None
    if log_type:
        if endpoint:
            heading = f"===== {timestamp} | {level} | {log_type} | {endpoint} | {event} ====="
        else:
            heading = f"===== {timestamp} | {level} | {log_type} | {event} ====="
    elif endpoint:
        heading = f"===== {timestamp} | {level} | {endpoint} | {event} ====="
    else:
        heading = f"===== {timestamp} | {level} | {event} ====="
    payload = json.dumps(event_dict, default=str)
    return f"{heading}\n{payload}"


def setup_logging():
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(ReadableJsonFormatter())

    handlers = [console_handler]
    if settings.LOG_TO_LOGSTASH:
        logstash_handler = JsonLineTcpHandler(
            settings.LOGSTASH_HOST,
            settings.LOGSTASH_PORT,
        )
        logstash_handler.setFormatter(JsonLineFormatter())
        handlers.append(logstash_handler)

    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL),
        handlers=handlers,
        force=True,
    )

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.format_exc_info,
            render_log_entry,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
