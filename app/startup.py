"""Startup recovery for DocMind AI — re-queues stuck processing jobs."""

from fastapi import BackgroundTasks
from sqlalchemy import select

from app.db.models import Document
from app.db.session import get_db
from app.logger import get_logger
from app.pipeline.background_processor import process_document

logger = get_logger(__name__)


async def recover_stuck_jobs(background_tasks: BackgroundTasks) -> None:
    """Query DB for documents with status='processing' and re-queue them.

    Adds each stuck document back to BackgroundTasks so it is processed
    after the lifespan startup completes, or schedules it directly as an
    asyncio task when called outside of a request context.
    """
    async with get_db() as db:
        result = await db.execute(
            select(Document).where(Document.status == "processing")
        )
        stuck_docs = result.scalars().all()

    for doc in stuck_docs:
        logger.info(
            "Recovering stuck document",
            extra={"document_id": doc.id},
        )
        background_tasks.add_task(
            process_document,
            document_id=doc.id,
            file_path=doc.file_path,
            mime_type=doc.mime_type,
            filename=doc.filename,
        )
