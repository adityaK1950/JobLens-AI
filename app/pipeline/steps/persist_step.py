"""PersistStep: write analysis results to the analysis_sessions table."""

import json

from sqlalchemy import select

from app.db.session import get_db
from app.db.models import AnalysisSession
from app.pipeline.schemas import AnalysisSchema
from app.pipeline.scoring import get_match_label
from app.logger import get_logger

logger = get_logger(__name__)


class PersistStep:
    async def save_ready(
        self,
        session_id: str,
        schema: AnalysisSchema,
        keyword_score: float | None,
        embedding_score: float | None,
        match_score: float | None,
    ) -> None:
        """Write all analysis fields to analysis_sessions table and set status='ready'."""
        async with get_db() as db:
            result = await db.execute(
                select(AnalysisSession).where(AnalysisSession.id == session_id)
            )
            session = result.scalar_one_or_none()
            if session is None:
                logger.warning(
                    "PersistStep.save_ready: session not found",
                    extra={"session_id": session_id},
                )
                return

            session.status = "ready"
            session.job_title = schema.job_title
            session.company_name = schema.company_name
            session.summary = schema.jd_summary
            session.match_score = match_score
            session.match_label = get_match_label(match_score) if match_score is not None else None
            session.keyword_score = keyword_score
            session.embedding_score = embedding_score
            session.llm_score = schema.llm_score
            session.gap_analysis = json.dumps(schema.gap_analysis.model_dump())
            session.interview_questions = json.dumps(
                [q.model_dump() for q in schema.interview_questions]
            )
            session.study_roadmap = json.dumps(
                [w.model_dump() for w in schema.study_roadmap]
            )
            session.resume_bullets = json.dumps(
                [b.model_dump() for b in schema.resume_bullets]
            )
            session.skill_match_keywords = json.dumps(schema.skill_match_keywords)

        logger.info(
            "PersistStep: session saved as ready",
            extra={"session_id": session_id},
        )

    async def save_error(self, session_id: str, error_message: str) -> None:
        """Set status='error' and store the error message."""
        async with get_db() as db:
            result = await db.execute(
                select(AnalysisSession).where(AnalysisSession.id == session_id)
            )
            session = result.scalar_one_or_none()
            if session is None:
                logger.warning(
                    "PersistStep.save_error: session not found",
                    extra={"session_id": session_id},
                )
                return

            session.status = "error"
            session.error_message = error_message

        logger.error(
            "PersistStep: session saved as error: %s",
            error_message,
            extra={"session_id": session_id},
        )
