"""JobLens AI analysis endpoints."""

from __future__ import annotations

import json
import uuid
from datetime import datetime

from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException
from sqlalchemy import select

from app.auth import verify_token
from app.db.models import AnalysisSession, ChatHistory
from app.db.session import get_db
from app.logger import get_logger
from app.pipeline.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    ChatRequest,
    ChatResponse,
    ScoreExplanation,
    SessionSummary,
)
from app.rate_limiter import global_llm_limiter, per_token_limiter

logger = get_logger(__name__)

router = APIRouter(prefix="/api/analysis", tags=["analysis"])

# Lazy singletons — initialized on first request to avoid import-time side effects
_engine = None
_qa_chain = None


def _get_engine():
    global _engine
    if _engine is None:
        from app.pipeline.analysis_engine import AnalysisEngine
        _engine = AnalysisEngine()
    return _engine


def _get_qa_chain():
    global _qa_chain
    if _qa_chain is None:
        from app.pipeline.qa_chain import QAChain
        _qa_chain = QAChain()
    return _qa_chain


def _extract_jd_keywords(jd_text: str, top_n: int = 25) -> list[str]:
    """Extract meaningful skill/tool keywords from JD text.
    
    Uses TF-IDF but filters aggressively to keep only multi-character,
    meaningful terms — removes single letters, common filler words, and
    generic English words that aren't skills or tools.
    """
    import re
    from sklearn.feature_extraction.text import TfidfVectorizer

    # Extended stop words — common English words that aren't skills
    EXTRA_STOP = {
        "ability", "across", "also", "analytical", "analyze", "attention",
        "background", "based", "best", "bi", "build", "candidate", "candidates",
        "collaborate", "communication", "company", "complex", "conduct",
        "create", "cross", "data", "day", "decision", "decisions", "deliver",
        "department", "departments", "detail", "develop", "different", "drive",
        "effectively", "ensure", "environment", "erp", "excellent", "experience",
        "fast", "finance", "functional", "good", "great", "help", "high",
        "ideal", "implement", "improve", "including", "information", "insights",
        "involve", "involves", "job", "key", "knowledge", "large", "lead",
        "like", "maintain", "make", "manage", "microsoft", "multiple", "need",
        "new", "operations", "oracle", "organization", "organizational",
        "paced", "perform", "performance", "position", "present", "process",
        "processes", "provide", "quality", "related", "reporting", "reports",
        "required", "requirements", "responsibilities", "role", "roles",
        "sales", "sap", "skills", "soft", "stakeholders", "strong", "support",
        "systems", "tableau", "team", "technical", "tools", "understand",
        "use", "using", "various", "well", "will", "within", "work", "working",
        "years", "ability", "accuracy", "accurate", "act", "action", "ad",
        "add", "age", "ago", "aid", "aim", "air", "all", "allow", "along",
        "already", "always", "among", "an", "and", "any", "apply", "are",
        "area", "areas", "around", "as", "ask", "at", "available", "away",
        "be", "been", "before", "being", "between", "both", "but", "by",
        "can", "case", "cases", "change", "changes", "clear", "close",
        "come", "comes", "common", "complete", "concern", "consider",
        "contact", "continue", "control", "core", "could", "current",
        "currently", "define", "design", "detail", "details", "do", "does",
        "done", "down", "due", "during", "each", "end", "enough", "even",
        "every", "example", "existing", "expect", "expected", "fact",
        "far", "few", "find", "first", "follow", "for", "form", "found",
        "from", "full", "further", "general", "get", "give", "given",
        "go", "going", "got", "grow", "growth", "had", "has", "have",
        "he", "her", "here", "him", "his", "how", "however", "if", "in",
        "into", "is", "it", "its", "just", "keep", "large", "last",
        "later", "learn", "less", "level", "levels", "likely", "list",
        "long", "look", "looking", "lot", "low", "made", "main", "many",
        "may", "me", "meet", "meeting", "might", "more", "most", "much",
        "must", "my", "next", "no", "not", "now", "number", "of", "off",
        "often", "on", "once", "one", "only", "open", "or", "other",
        "our", "out", "over", "own", "part", "people", "per", "place",
        "plan", "point", "points", "possible", "potential", "practice",
        "practices", "previous", "prior", "problem", "problems", "project",
        "projects", "put", "rather", "reach", "real", "really", "recent",
        "requests", "result", "results", "right", "run", "same", "see",
        "set", "should", "show", "since", "so", "some", "something",
        "specific", "start", "state", "still", "such", "take", "than",
        "that", "the", "their", "them", "then", "there", "these", "they",
        "this", "those", "through", "time", "to", "together", "too",
        "top", "toward", "type", "under", "up", "us", "value", "very",
        "via", "want", "was", "way", "we", "what", "when", "where",
        "which", "while", "who", "why", "with", "without", "would",
        "write", "written", "you", "your",
    }

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=top_n * 3,  # get more then filter
            ngram_range=(1, 2),       # include bigrams like "power bi", "data analysis"
            min_df=1,
            token_pattern=r"[a-zA-Z][a-zA-Z0-9+#\-\.]{2,}",  # min 3 chars, allow C++, .NET etc
        )
        vectorizer.fit_transform([jd_text])
        terms = list(vectorizer.get_feature_names_out())

        # Filter: remove extra stop words, single chars, pure numbers
        filtered = [
            t for t in terms
            if t.lower() not in EXTRA_STOP
            and len(t) >= 3
            and not t.isdigit()
            and not all(c.isdigit() or c in "+-." for c in t)
        ]

        return filtered[:top_n]
    except Exception:
        return []


@router.post("/analyze", response_model=AnalyzeResponse, dependencies=[Depends(verify_token)])
async def analyze(
    request: AnalyzeRequest,
    background_tasks: BackgroundTasks,
    authorization: str | None = Header(default=None),
) -> AnalyzeResponse:
    """Start a new analysis session."""
    per_token_limiter.check(authorization or "anonymous")

    if not request.jd_text or not request.jd_text.strip():
        raise HTTPException(status_code=400, detail="jd_text must not be empty")

    session_id = str(uuid.uuid4())
    now = datetime.now()

    async with get_db() as db:
        session = AnalysisSession(
            id=session_id,
            created_at=now,
            jd_text=request.jd_text,
            resume_text=request.resume_text,
            job_title=request.job_title,
            company_name=request.company_name,
            status="processing",
        )
        db.add(session)

    logger.info("Created analysis session", extra={"session_id": session_id})

    background_tasks.add_task(
        _get_engine().run,
        session_id,
        request.jd_text,
        request.resume_text,
        request.job_title,
        request.company_name,
    )

    return AnalyzeResponse(session_id=session_id, status="processing")


@router.get("/sessions", response_model=list[SessionSummary], dependencies=[Depends(verify_token)])
async def list_sessions() -> list[SessionSummary]:
    """Return all sessions ordered by created_at desc."""
    async with get_db() as db:
        result = await db.execute(
            select(AnalysisSession).order_by(AnalysisSession.created_at.desc())
        )
        sessions = result.scalars().all()

    return [
        SessionSummary(
            id=s.id,
            job_title=s.job_title,
            company_name=s.company_name,
            match_score=s.match_score,
            match_label=s.match_label,
            status=s.status,
            created_at=s.created_at,
        )
        for s in sessions
    ]


@router.get("/sessions/{session_id}", dependencies=[Depends(verify_token)])
async def get_session(session_id: str) -> dict:
    """Return full session record with JSON fields deserialized."""
    async with get_db() as db:
        result = await db.execute(
            select(AnalysisSession).where(AnalysisSession.id == session_id)
        )
        session = result.scalar_one_or_none()

    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "id": session.id,
        "created_at": session.created_at.isoformat(),
        "job_title": session.job_title,
        "company_name": session.company_name,
        "jd_text": session.jd_text,
        "resume_text": session.resume_text,
        "match_score": session.match_score,
        "match_label": session.match_label,
        "status": session.status,
        "error_message": session.error_message,
        "summary": session.summary,
        "keyword_score": session.keyword_score,
        "embedding_score": session.embedding_score,
        "llm_score": session.llm_score,
        "gap_analysis": json.loads(session.gap_analysis) if session.gap_analysis else None,
        "interview_questions": json.loads(session.interview_questions) if session.interview_questions else None,
        "study_roadmap": json.loads(session.study_roadmap) if session.study_roadmap else None,
        "resume_bullets": json.loads(session.resume_bullets) if session.resume_bullets else None,
        "skill_match_keywords": json.loads(session.skill_match_keywords) if session.skill_match_keywords else [],
    }


@router.get(
    "/sessions/{session_id}/score-explanation",
    response_model=ScoreExplanation,
    dependencies=[Depends(verify_token)],
)
async def score_explanation(session_id: str) -> ScoreExplanation:
    """Return score breakdown and human-readable explanation."""
    async with get_db() as db:
        result = await db.execute(
            select(AnalysisSession).where(AnalysisSession.id == session_id)
        )
        session = result.scalar_one_or_none()

    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    if session.status != "ready" or session.match_score is None:
        raise HTTPException(status_code=404, detail="Score not available yet")

    keyword_score = session.keyword_score or 0.0
    embedding_score = session.embedding_score or 0.0
    llm_score = session.llm_score or 0.0
    final_score = session.match_score

    # matched_keywords: skill_match_keywords stored from analysis
    matched_keywords: list[str] = (
        json.loads(session.skill_match_keywords) if session.skill_match_keywords else []
    )

    # missing_keywords: use LLM-generated skills_to_learn from gap analysis (most accurate)
    # Fall back to TF-IDF extraction if gap analysis not available
    missing_keywords: list[str] = []
    if session.gap_analysis:
        try:
            gap = json.loads(session.gap_analysis)
            missing_keywords = gap.get("skills_to_learn", [])
        except Exception:
            pass

    if not missing_keywords:
        # Fallback: TF-IDF keywords not in matched set
        matched_lower = {kw.lower() for kw in matched_keywords}
        jd_keywords = _extract_jd_keywords(session.jd_text)
        missing_keywords = [kw for kw in jd_keywords if kw.lower() not in matched_lower]

    explanation = (
        f"Your score is {final_score}% because {keyword_score:.1f}% of JD keywords appear in your resume "
        f"(40% weight), your experience has {embedding_score:.1f}% semantic similarity to the role "
        f"(30% weight), and the AI assessed your fit at {llm_score:.1f}% (30% weight)."
    )

    return ScoreExplanation(
        session_id=session_id,
        final_score=final_score,
        keyword_score=keyword_score,
        embedding_score=embedding_score,
        llm_score=llm_score,
        matched_keywords=matched_keywords,
        missing_keywords=missing_keywords,
        explanation=explanation,
    )


@router.post("/chat", response_model=ChatResponse, dependencies=[Depends(verify_token)])
async def chat(
    request: ChatRequest,
    authorization: str | None = Header(default=None),
) -> ChatResponse:
    """RAG chat over a session's JD."""
    global_llm_limiter.check()

    async with get_db() as db:
        result = await db.execute(
            select(AnalysisSession).where(AnalysisSession.id == request.session_id)
        )
        session = result.scalar_one_or_none()

        if session is None:
            raise HTTPException(status_code=404, detail="Session not found")

        if session.status != "ready":
            raise HTTPException(status_code=409, detail="Session is not ready yet")

        # Load chat history for conversational context
        history_result = await db.execute(
            select(ChatHistory)
            .where(ChatHistory.session_id == request.session_id)
            .order_by(ChatHistory.created_at)
        )
        history_rows = history_result.scalars().all()

    # Build (user, assistant) pairs from history
    history_pairs: list[tuple[str, str]] = []
    pending_user: str | None = None
    for row in history_rows:
        if row.role == "user":
            pending_user = row.content
        elif row.role == "assistant" and pending_user is not None:
            history_pairs.append((pending_user, row.content))
            pending_user = None

    answer = await _get_qa_chain().ask_session(
        session_id=request.session_id,
        question=request.question,
        history=history_pairs,
    )

    logger.info("Chat answered", extra={"session_id": request.session_id})
    return ChatResponse(answer=answer, session_id=request.session_id)
