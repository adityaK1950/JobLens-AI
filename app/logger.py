"""Structured JSON logger for DocMind AI."""

import logging
import sys
from contextvars import ContextVar
from datetime import datetime, timezone

from pythonjsonlogger import jsonlogger

from app import config

# Context variable for injecting document_id into log records within a request scope
document_id_ctx: ContextVar[str] = ContextVar("document_id_ctx", default="")


class DocMindJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter that adds document_id and ISO 8601 timestamp."""

    def add_fields(
        self,
        log_record: dict,
        record: logging.LogRecord,
        message_dict: dict,
    ) -> None:
        super().add_fields(log_record, record, message_dict)

        # ISO 8601 timestamp
        log_record["timestamp"] = datetime.fromtimestamp(
            record.created, tz=timezone.utc
        ).isoformat()

        # Normalise level field name
        log_record["level"] = record.levelname

        # Inject document_id when set in context
        doc_id = document_id_ctx.get()
        if doc_id:
            log_record["document_id"] = doc_id

        # Remove redundant fields added by the base formatter
        log_record.pop("asctime", None)
        log_record.pop("levelname", None)


def _build_handler() -> logging.StreamHandler:
    handler = logging.StreamHandler(sys.stdout)
    formatter = DocMindJsonFormatter(
        fmt="%(timestamp)s %(level)s %(message)s",
        rename_fields={"message": "message"},
    )
    handler.setFormatter(formatter)
    return handler


def _configure_root_logger() -> None:
    level = getattr(logging, config.LOG_LEVEL.upper(), logging.INFO)
    root = logging.getLogger()
    if not root.handlers:
        root.addHandler(_build_handler())
    root.setLevel(level)


_configure_root_logger()


def get_logger(name: str) -> logging.Logger:
    """Return a named logger configured with the DocMind JSON formatter."""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, config.LOG_LEVEL.upper(), logging.INFO))
    return logger
