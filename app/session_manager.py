"""Session manager with LRU eviction and idle expiry for DocMind AI."""

from __future__ import annotations

from collections import OrderedDict
from datetime import datetime, timedelta, timezone

from app.logger import get_logger
from app.pipeline.qa_chain import ChatSession

logger = get_logger(__name__)

_MAX_SESSIONS = 1000
_IDLE_TIMEOUT = timedelta(minutes=30)


class SessionManager:
    def __init__(self) -> None:
        self._sessions: OrderedDict[str, ChatSession] = OrderedDict()

    def get_or_create(self, doc_id: str) -> ChatSession:
        if doc_id in self._sessions:
            self._sessions.move_to_end(doc_id)
            return self._sessions[doc_id]

        # Evict LRU if at capacity
        if len(self._sessions) >= _MAX_SESSIONS:
            evicted_id, _ = self._sessions.popitem(last=False)
            logger.info("Evicted LRU session", extra={"document_id": evicted_id})

        session = ChatSession(doc_id=doc_id)
        self._sessions[doc_id] = session
        return session

    def expire_idle(self) -> None:
        cutoff = datetime.now(timezone.utc) - _IDLE_TIMEOUT
        expired = [
            doc_id
            for doc_id, session in self._sessions.items()
            if session.last_active < cutoff
        ]
        for doc_id in expired:
            del self._sessions[doc_id]
            logger.info("Expired idle session", extra={"document_id": doc_id})


session_manager = SessionManager()
