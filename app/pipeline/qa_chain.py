"""QA chain for DocMind AI — uses Groq LLM + local embeddings."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import AsyncGenerator

from langchain_groq import ChatGroq

from app import config
from app.exceptions import LLMTimeoutError
from app.logger import get_logger
from app.pipeline.embedder import _get_model
from app.pipeline.vector_store import VectorStore

logger = get_logger(__name__)


@dataclass
class ChatSession:
    doc_id: str
    history: list[tuple[str, str]] = field(default_factory=list)
    last_active: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class QAChain:
    def __init__(self) -> None:
        self._llm = ChatGroq(
            model=config.LLM_MODEL,
            api_key=config.GROQ_API_KEY,
            timeout=config.LLM_TIMEOUT_SECONDS,
        )

    def _build_prompt(self, doc_id: str, question: str, session: ChatSession, vector_store: VectorStore) -> tuple[str, list[str]]:
        query_embedding = _get_model().encode([question])[0].tolist()
        chunks = vector_store.retrieve(doc_id, query_embedding, k=4)

        if not chunks:
            return "", []

        context = "\n\n".join(chunks)
        history_lines = [f"User: {q}\nAssistant: {a}" for q, a in session.history]
        history_block = "\n".join(history_lines)

        prompt = (
            "You are a helpful assistant. Answer the question using only the context below.\n\n"
            f"Context:\n{context}\n\n"
        )
        if history_block:
            prompt += f"Conversation history:\n{history_block}\n\n"
        prompt += f"Question: {question}\nAnswer:"
        return prompt, chunks

    def ask(self, doc_id: str, question: str, session: ChatSession, vector_store: VectorStore) -> str:
        prompt, chunks = self._build_prompt(doc_id, question, session, vector_store)
        if not chunks:
            return "I couldn't find that information in the document."

        try:
            response = self._llm.invoke(prompt)
        except TimeoutError as exc:
            raise LLMTimeoutError("LLM call timed out") from exc

        answer = response.content if hasattr(response, "content") else str(response)
        session.history.append((question, answer))
        session.last_active = datetime.now(timezone.utc)
        return answer

    async def ask_stream(
        self,
        doc_id: str,
        question: str,
        session: ChatSession,
        vector_store: VectorStore,
    ) -> AsyncGenerator[str, None]:
        prompt, chunks = self._build_prompt(doc_id, question, session, vector_store)
        if not chunks:
            yield "I couldn't find that information in the document."
            return

        full_answer = ""
        try:
            async for chunk in self._llm.astream(prompt):
                token = chunk.content if hasattr(chunk, "content") else str(chunk)
                if token:
                    full_answer += token
                    yield token
        except TimeoutError as exc:
            raise LLMTimeoutError("LLM call timed out") from exc

        session.history.append((question, full_answer))
        session.last_active = datetime.now(timezone.utc)

    async def ask_session(self, session_id: str, question: str, history: list[tuple[str, str]]) -> str:
        """RAG chat over JD chunks for a given session (joblens_sessions table)."""
        import uuid
        from datetime import datetime
        from sqlalchemy import select
        from app.db.session import get_db
        from app.db.models import ChatHistory, AnalysisSession

        query_embedding = _get_model().encode([question])[0].tolist()
        joblens_store = VectorStore(table_name="joblens_sessions")
        chunks = joblens_store.retrieve(session_id, query_embedding, k=5)

        # Always fetch session metadata as fallback context
        session_context = ""
        async with get_db() as db:
            result = await db.execute(
                select(AnalysisSession).where(AnalysisSession.id == session_id)
            )
            session_obj = result.scalar_one_or_none()
            if session_obj:
                session_context = f"Job Title: {session_obj.job_title or 'Unknown'}\n"
                if session_obj.summary:
                    session_context += f"Role Summary: {session_obj.summary}\n"
                if session_obj.jd_text:
                    session_context += f"\nJob Description:\n{session_obj.jd_text[:2000]}"

        # Use retrieved chunks if available, otherwise fall back to session context
        if chunks:
            context = "\n\n".join(chunks)
        elif session_context:
            context = session_context
        else:
            context = "No job description context available."

        history_block = "\n".join(f"User: {q}\nAssistant: {a}" for q, a in history)

        prompt = (
            "You are JobLens AI, an expert career coach and interview preparation specialist. "
            "Help the candidate prepare for this specific role. Answer their question thoughtfully "
            "based on the job description context. If they ask about their fit, give honest, "
            "constructive advice. If they ask what to study, be specific and practical.\n\n"
            f"Context:\n{context}\n\n"
        )
        if history_block:
            prompt += f"Conversation history:\n{history_block}\n\n"
        prompt += f"Question: {question}\nAnswer:"

        response = self._llm.invoke(prompt)
        answer = response.content if hasattr(response, "content") else str(response)

        # Persist to chat_history
        now = datetime.now()
        async with get_db() as db:
            db.add(ChatHistory(id=str(uuid.uuid4())[:8], session_id=session_id, role="user", content=question, created_at=now))
            db.add(ChatHistory(id=str(uuid.uuid4())[:8], session_id=session_id, role="assistant", content=answer, created_at=now))

        return answer
