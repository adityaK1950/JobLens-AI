"""Integration tests for the JobLens AI analysis pipeline.

Tests cover the API layer only — no LLM mocking, no auth (DEBUG=true).
"""

from __future__ import annotations

import asyncio
import time
import uuid
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import AsyncClient

SAMPLE_JD = (
    "We are looking for a Python engineer with FastAPI and cloud experience "
    "to build scalable REST APIs in a collaborative team environment."
)


# ── 1. POST /analyze with valid jd_text returns 200 + session_id + processing ─

@pytest.mark.asyncio
async def test_analyze_returns_session_id(client: AsyncClient):
    """POST /analyze with valid jd_text returns 200 with session_id and status=processing."""
    with patch("app.api.analysis._get_engine") as mock_get_engine:
        mock_engine = MagicMock()
        mock_engine.run = AsyncMock()
        mock_get_engine.return_value = mock_engine

        resp = await client.post("/api/analysis/analyze", json={"jd_text": SAMPLE_JD})

    assert resp.status_code == 200
    data = resp.json()
    assert "session_id" in data
    assert data["status"] == "processing"
    assert isinstance(data["session_id"], str)
    assert len(data["session_id"]) > 0


# ── 2. POST /analyze with empty jd_text returns 400 ──────────────────────────

@pytest.mark.asyncio
async def test_analyze_empty_jd_returns_400(client: AsyncClient):
    """POST /analyze with empty jd_text returns 400."""
    resp = await client.post("/api/analysis/analyze", json={"jd_text": "   "})
    assert resp.status_code == 400


# ── 3. GET /sessions/nonexistent returns 404 ─────────────────────────────────

@pytest.mark.asyncio
async def test_get_session_not_found_returns_404(client: AsyncClient):
    """GET /sessions/{id} for an unknown id returns 404."""
    resp = await client.get("/api/analysis/sessions/nonexistent-id-that-does-not-exist")
    assert resp.status_code == 404


# ── 4. GET /sessions returns a list (may be empty) ───────────────────────────

@pytest.mark.asyncio
async def test_get_sessions_returns_list(client: AsyncClient):
    """GET /sessions returns a JSON list (may be empty)."""
    resp = await client.get("/api/analysis/sessions")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


# ── 5. POST /chat with fake session_id returns 404 ───────────────────────────

@pytest.mark.asyncio
async def test_chat_on_nonexistent_session_returns_404(client: AsyncClient):
    """POST /chat with a non-existent session_id returns 404."""
    resp = await client.post(
        "/api/analysis/chat",
        json={"session_id": str(uuid.uuid4()), "question": "What skills do I need?"},
    )
    assert resp.status_code == 404


# ── 6. POST /chat on a processing session returns 409 ────────────────────────

@pytest.mark.asyncio
async def test_chat_on_processing_session_returns_409(client: AsyncClient):
    """POST /analyze then immediately POST /chat returns 409 (session still processing)."""
    with patch("app.api.analysis._get_engine") as mock_get_engine:
        mock_engine = MagicMock()
        mock_engine.run = AsyncMock()  # no-op — session stays in processing
        mock_get_engine.return_value = mock_engine

        resp = await client.post("/api/analysis/analyze", json={"jd_text": SAMPLE_JD})
        assert resp.status_code == 200
        session_id = resp.json()["session_id"]

    resp = await client.post(
        "/api/analysis/chat",
        json={"session_id": session_id, "question": "What skills do I need?"},
    )
    assert resp.status_code == 409


# ── 7. GET /sessions/fake/score-explanation returns 404 ──────────────────────

@pytest.mark.asyncio
async def test_score_explanation_not_found_returns_404(client: AsyncClient):
    """GET /sessions/{id}/score-explanation for a non-existent session returns 404."""
    resp = await client.get(
        f"/api/analysis/sessions/{uuid.uuid4()}/score-explanation"
    )
    assert resp.status_code == 404


# ── 8. Session list ordering — first result has later created_at ──────────────

@pytest.mark.asyncio
async def test_session_list_ordering(client: AsyncClient):
    """Create 2 sessions, GET /sessions, verify first result has later created_at."""
    from app.db.models import AnalysisSession
    from app.db.session import get_db

    earlier_id = str(uuid.uuid4())
    later_id = str(uuid.uuid4())
    now = datetime.now()

    async with get_db() as db:
        db.add(AnalysisSession(
            id=earlier_id,
            created_at=now - timedelta(hours=1),
            jd_text="Earlier job description",
            status="ready",
        ))
        db.add(AnalysisSession(
            id=later_id,
            created_at=now,
            jd_text="Later job description",
            status="ready",
        ))

    resp = await client.get("/api/analysis/sessions")
    assert resp.status_code == 200
    sessions = resp.json()

    # Filter to only our two test sessions
    our_sessions = [s for s in sessions if s["id"] in {earlier_id, later_id}]
    assert len(our_sessions) == 2

    # First result should have the later created_at
    assert our_sessions[0]["id"] == later_id
    assert our_sessions[0]["created_at"] > our_sessions[1]["created_at"]
