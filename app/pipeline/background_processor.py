"""Background document processing pipeline for DocMind AI."""

import asyncio
import json
from datetime import datetime
from pathlib import Path

from sqlalchemy import select

from app import config
from app.db.models import Document
from app.db.session import get_db
from app.logger import get_logger
from app.notifier import notifier
from app.pipeline.embedder import Embedder
from app.pipeline.loader import Loader
from app.pipeline.summarizer import Summarizer
from app.pipeline.vector_store import VectorStore

logger = get_logger(__name__)

# Lazy singletons — initialized on first call to avoid requiring OPENAI_API_KEY at import time
_loader: Loader | None = None
_embedder: Embedder | None = None
_vector_store: VectorStore | None = None
_summarizer: Summarizer | None = None


def _get_loader() -> Loader:
    global _loader
    if _loader is None:
        _loader = Loader()
    return _loader


def _get_embedder() -> Embedder:
    global _embedder
    if _embedder is None:
        _embedder = Embedder()
    return _embedder


def _get_vector_store() -> VectorStore:
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store


def _get_summarizer() -> Summarizer:
    global _summarizer
    if _summarizer is None:
        _summarizer = Summarizer()
    return _summarizer


async def process_document(
    document_id: str,
    file_path: str,
    mime_type: str,
    filename: str,
) -> None:
    """Orchestrate the full document ingestion pipeline with retry logic."""
    last_exc: Exception | None = None

    for attempt in range(1, config.BG_MAX_RETRIES + 1):
        try:
            logger.info(
                "Starting document processing (attempt %d/%d)",
                attempt,
                config.BG_MAX_RETRIES,
                extra={"document_id": document_id},
            )

            # Step 1: Extract text
            text = _get_loader().extract_text(Path(file_path), mime_type)
            logger.info("Text extracted", extra={"document_id": document_id})

            # Step 2: Chunk text
            chunks = _get_embedder().chunk(text)
            logger.info("Text chunked into %d pieces", len(chunks), extra={"document_id": document_id})

            # Step 3: Embed chunks
            embeddings = _get_embedder().embed(chunks)
            logger.info("Embeddings generated", extra={"document_id": document_id})

            # Step 4: Persist to vector store
            _get_vector_store().persist(document_id, chunks, embeddings)
            logger.info("Chunks persisted to vector store", extra={"document_id": document_id})

            # Step 5: Summarize
            result = _get_summarizer().summarize(text)
            logger.info("Summarization complete", extra={"document_id": document_id})

            # Step 6: Update DB with ready status
            async with get_db() as db:
                doc = await db.get(Document, document_id)
                if doc is not None:
                    doc.status = "ready"
                    doc.summary = result.summary
                    doc.key_points = json.dumps(result.key_points)
                    doc.faqs = json.dumps(result.faqs)
                    doc.updated_at = datetime.now()

            logger.info(
                "Document status set to ready",
                extra={"document_id": document_id},
            )

            # Step 7: Notify
            await notifier.notify(document_id, filename, datetime.now())
            logger.info("Notification sent", extra={"document_id": document_id})

            return  # Success — exit retry loop

        except Exception as exc:
            last_exc = exc
            logger.error(
                "Processing attempt %d failed: %s",
                attempt,
                exc,
                extra={"document_id": document_id},
            )
            if attempt < config.BG_MAX_RETRIES:
                await asyncio.sleep(1)

    # All retries exhausted — mark document as failed
    logger.error(
        "Document processing failed after %d attempts",
        config.BG_MAX_RETRIES,
        extra={"document_id": document_id},
    )
    async with get_db() as db:
        doc = await db.get(Document, document_id)
        if doc is not None:
            doc.status = "failed"
            doc.error_message = str(last_exc)
            doc.updated_at = datetime.now()
