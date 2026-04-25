"""Document upload, status, summary, and delete endpoints."""

import json
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy import select

from app import config
from app.auth import verify_token
from app.db.models import Document
from app.db.session import get_db
from app.logger import get_logger
from app.pipeline.background_processor import process_document
from app.pipeline.vector_store import VectorStore
from app.rate_limiter import per_token_limiter

logger = get_logger(__name__)

router = APIRouter()

_ALLOWED_MIME_TYPES = {"application/pdf", "text/plain", "text/markdown"}
_MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

_vector_store = VectorStore()


class DocumentListItem(BaseModel):
    document_id: str
    filename: str
    status: str
    uploaded_at: str


class UploadResponse(BaseModel):
    document_id: str
    status: str


class StatusResponse(BaseModel):
    document_id: str
    filename: str
    status: str


class SummaryResponse(BaseModel):
    document_id: str
    summary: str
    key_points: list[str]
    faqs: list[dict]


@router.get("/documents", response_model=list[DocumentListItem])
async def list_documents(
    _: None = Depends(verify_token),
) -> list[DocumentListItem]:
    """Return all documents ordered by upload time descending."""
    async with get_db() as db:
        result = await db.execute(
            select(Document).order_by(Document.uploaded_at.desc())
        )
        docs = result.scalars().all()

    return [
        DocumentListItem(
            document_id=doc.id,
            filename=doc.filename,
            status=doc.status,
            uploaded_at=doc.uploaded_at.isoformat(),
        )
        for doc in docs
    ]


@router.post("/documents", status_code=202, response_model=UploadResponse)
async def upload_document(
    file: UploadFile,
    background_tasks: BackgroundTasks,
    _: None = Depends(verify_token),
) -> UploadResponse:
    """Upload a document for processing."""
    # Rate limit check
    per_token_limiter.check(file.filename or "unknown")

    # Validate MIME type
    mime_type = file.content_type or ""
    if mime_type not in _ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=400, detail=f"Unsupported MIME type: {mime_type}")

    # Read file content and validate size
    content = await file.read()
    if len(content) > _MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File size exceeds 10 MB limit")

    document_id = str(uuid.uuid4())
    filename = file.filename or "upload"
    dest_path = Path(config.UPLOAD_DIR) / f"{document_id}_{filename}"

    # Ensure upload dir exists
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    dest_path.write_bytes(content)

    now = datetime.now()
    async with get_db() as db:
        doc = Document(
            id=document_id,
            filename=filename,
            mime_type=mime_type,
            file_path=str(dest_path),
            status="processing",
            uploaded_at=now,
            updated_at=now,
        )
        db.add(doc)

    background_tasks.add_task(
        process_document,
        document_id=document_id,
        file_path=str(dest_path),
        mime_type=mime_type,
        filename=filename,
    )

    logger.info("Document uploaded", extra={"document_id": document_id})
    return UploadResponse(document_id=document_id, status="processing")


@router.get("/documents/{document_id}/status", response_model=StatusResponse)
async def get_document_status(
    document_id: str,
    _: None = Depends(verify_token),
) -> StatusResponse:
    """Return the processing status of a document."""
    async with get_db() as db:
        doc = await db.get(Document, document_id)

    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")

    return StatusResponse(
        document_id=doc.id,
        filename=doc.filename,
        status=doc.status,
    )


@router.get("/documents/{document_id}/summary", response_model=SummaryResponse)
async def get_document_summary(
    document_id: str,
    _: None = Depends(verify_token),
) -> SummaryResponse:
    """Return the summary for a ready document."""
    async with get_db() as db:
        doc = await db.get(Document, document_id)

    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")

    if doc.status != "ready":
        raise HTTPException(status_code=409, detail=f"Document is not ready (status: {doc.status})")

    key_points: list[str] = json.loads(doc.key_points) if doc.key_points else []
    faqs: list[dict] = json.loads(doc.faqs) if doc.faqs else []

    return SummaryResponse(
        document_id=doc.id,
        summary=doc.summary or "",
        key_points=key_points,
        faqs=faqs,
    )


@router.delete("/documents/{document_id}", status_code=200)
async def delete_document(
    document_id: str,
    _: None = Depends(verify_token),
) -> dict:
    """Delete a document: file from disk, vector chunks, and DB record."""
    async with get_db() as db:
        doc = await db.get(Document, document_id)

        if doc is None:
            raise HTTPException(status_code=404, detail="Document not found")

        # Delete file from disk
        file_path = Path(doc.file_path)
        if file_path.exists():
            file_path.unlink()
        else:
            logger.warning("File not found on disk during delete", extra={"document_id": document_id})

        # Delete from vector store — 500 on error, no partial cleanup
        try:
            _vector_store.delete(document_id)
        except Exception as exc:
            logger.error("Vector store delete failed: %s", exc, extra={"document_id": document_id})
            raise HTTPException(status_code=500, detail="Failed to delete document from vector store")

        # Delete DB record
        await db.delete(doc)

    logger.info("Document deleted", extra={"document_id": document_id})
    return {"status": "deleted", "document_id": document_id}
