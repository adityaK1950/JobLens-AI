"""Chat endpoint for DocMind AI — supports both regular and streaming responses."""

import json
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.auth import verify_token
from app.db.models import Document
from app.db.session import get_db
from app.exceptions import LLMTimeoutError
from app.logger import get_logger
from app.pipeline.qa_chain import QAChain
from app.pipeline.vector_store import VectorStore
from app.rate_limiter import global_llm_limiter
from app.session_manager import session_manager

logger = get_logger(__name__)

router = APIRouter()

_qa_chain: QAChain | None = None
_vector_store: VectorStore | None = None


def _get_qa_chain() -> QAChain:
    global _qa_chain
    if _qa_chain is None:
        _qa_chain = QAChain()
    return _qa_chain


def _get_vector_store() -> VectorStore:
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    document_id: str


async def _get_doc_or_raise(document_id: str) -> Document:
    async with get_db() as db:
        doc = await db.get(Document, document_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.status != "ready":
        raise HTTPException(status_code=409, detail=f"Document is not ready (status: {doc.status})")
    return doc


@router.post("/documents/{document_id}/chat/stream")
async def chat_stream(
    document_id: str,
    request: ChatRequest,
    _: None = Depends(verify_token),
) -> StreamingResponse:
    """Stream answer tokens as Server-Sent Events."""
    await _get_doc_or_raise(document_id)
    global_llm_limiter.check()
    session = session_manager.get_or_create(document_id)

    async def generate() -> AsyncGenerator[str, None]:
        try:
            full_answer = ""
            async for token in _get_qa_chain().ask_stream(
                doc_id=document_id,
                question=request.question,
                session=session,
                vector_store=_get_vector_store(),
            ):
                full_answer += token
                yield f"data: {json.dumps({'token': token})}\n\n"
            # Final event with complete answer
            yield f"data: {json.dumps({'done': True, 'answer': full_answer})}\n\n"
        except LLMTimeoutError:
            yield f"data: {json.dumps({'error': 'LLM request timed out'})}\n\n"
        except Exception as exc:
            logger.error("Streaming error: %s", exc, extra={"document_id": document_id})
            yield f"data: {json.dumps({'error': 'An error occurred'})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.post("/documents/{document_id}/chat", response_model=ChatResponse)
async def chat(
    document_id: str,
    request: ChatRequest,
    _: None = Depends(verify_token),
) -> ChatResponse:
    """Non-streaming chat endpoint (fallback)."""
    await _get_doc_or_raise(document_id)
    global_llm_limiter.check()
    session = session_manager.get_or_create(document_id)

    try:
        answer = _get_qa_chain().ask(
            doc_id=document_id,
            question=request.question,
            session=session,
            vector_store=_get_vector_store(),
        )
    except LLMTimeoutError as exc:
        logger.error("LLM timeout during chat: %s", exc, extra={"document_id": document_id})
        raise HTTPException(status_code=504, detail="LLM request timed out")

    logger.info("Chat response generated", extra={"document_id": document_id})
    return ChatResponse(answer=answer, document_id=document_id)
