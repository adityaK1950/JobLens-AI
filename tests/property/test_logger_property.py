"""Property 17: Log records are valid JSON with required fields.

Validates: Requirements 9.1
"""

import io
import json
import logging
import uuid

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from app.logger import DocMindJsonFormatter, document_id_ctx, get_logger


def _capture_log_record(
    message: str,
    doc_id: str | None = None,
    level: int = logging.INFO,
) -> dict:
    """Emit a single log record and return it parsed as a dict."""
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    formatter = DocMindJsonFormatter(fmt="%(timestamp)s %(level)s %(message)s")
    handler.setFormatter(formatter)

    logger = logging.getLogger(f"test.prop17.{uuid.uuid4().hex}")
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    token = None
    if doc_id is not None:
        token = document_id_ctx.set(doc_id)
    try:
        logger.log(level, message)
    finally:
        if token is not None:
            document_id_ctx.reset(token)
        logger.removeHandler(handler)

    raw = stream.getvalue().strip()
    return json.loads(raw)


# Property 17: Log records are valid JSON with required fields
@settings(max_examples=100)
@given(message=st.text(), doc_id=st.uuids().map(str))
def test_property_17_log_record_has_required_fields_with_document_id(
    message: str, doc_id: str
) -> None:
    """Every log record is parseable JSON containing timestamp, level, message,
    and document_id when document_id_ctx is set.

    Validates: Requirements 9.1
    """
    record = _capture_log_record(message, doc_id=doc_id)

    assert "timestamp" in record, "Missing 'timestamp' field"
    assert "level" in record, "Missing 'level' field"
    assert "message" in record, "Missing 'message' field"
    assert "document_id" in record, "Missing 'document_id' field when doc_id is set"
    assert record["document_id"] == doc_id
    assert record["message"] == message


@settings(max_examples=100)
@given(message=st.text())
def test_property_17_log_record_has_required_fields_without_document_id(
    message: str,
) -> None:
    """Every log record without a document_id context contains timestamp, level,
    and message but NOT document_id.

    Validates: Requirements 9.1
    """
    record = _capture_log_record(message, doc_id=None)

    assert "timestamp" in record, "Missing 'timestamp' field"
    assert "level" in record, "Missing 'level' field"
    assert "message" in record, "Missing 'message' field"
    assert "document_id" not in record, "document_id should be absent when not set"
    assert record["message"] == message


@settings(max_examples=20)
@given(message=st.text())
def test_property_17_timestamp_is_iso8601(message: str) -> None:
    """The timestamp field must be a valid ISO 8601 string.

    Validates: Requirements 9.1
    """
    from datetime import datetime

    record = _capture_log_record(message)
    ts = record["timestamp"]
    # datetime.fromisoformat raises ValueError if not valid ISO 8601
    parsed = datetime.fromisoformat(ts)
    assert parsed is not None
