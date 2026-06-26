"""Structured logging configuration."""
from __future__ import annotations

import logging
import sys
from typing import Any

from pythonjsonlogger import jsonlogger

from app.core.config import get_settings

_REQUEST_ID_FIELD = "request_id"


class RequestContextFilter(logging.Filter):
    """Injects the current request id (if any) into log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        if not hasattr(record, _REQUEST_ID_FIELD):
            record.request_id = "-"
        return True


def configure_logging() -> None:
    """Configure root logging handlers based on application settings."""
    settings = get_settings()
    root = logging.getLogger()
    root.setLevel(settings.LOG_LEVEL)

    for handler in list(root.handlers):
        root.removeHandler(handler)

    handler = logging.StreamHandler(sys.stdout)
    handler.addFilter(RequestContextFilter())

    if settings.LOG_JSON:
        formatter: logging.Formatter = jsonlogger.JsonFormatter(
            "%(asctime)s %(levelname)s %(name)s %(message)s %(request_id)s"
        )
    else:
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | req=%(request_id)s | %(message)s"
        )

    handler.setFormatter(formatter)
    root.addHandler(handler)

    # Tame noisy third-party loggers.
    for noisy in ("uvicorn.access", "httpx", "httpcore"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


def bind_request_id(logger: logging.Logger, request_id: str) -> Any:
    return logging.LoggerAdapter(logger, {_REQUEST_ID_FIELD: request_id})
