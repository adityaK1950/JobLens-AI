"""AnalysisEngine: coordinator that calls pipeline steps in order."""

from app.pipeline.llm_provider import LLMProvider
from app.pipeline.resume_parser import ResumeParser
from app.pipeline.steps.embedding_step import EmbeddingStep
from app.pipeline.steps.scoring_step import ScoringStep
from app.pipeline.steps.retrieval_step import RetrievalStep
from app.pipeline.steps.prompt_builder import PromptBuilder
from app.pipeline.steps.llm_step import LLMStep
from app.pipeline.steps.persist_step import PersistStep
from app.exceptions import LLMExhaustedError, LLMTimeoutError
from app.logger import get_logger

logger = get_logger(__name__)


class AnalysisEngine:
    def __init__(self) -> None:
        self._llm = LLMProvider()
        self._resume_parser = ResumeParser(llm_provider=self._llm)
        self._embedding_step = EmbeddingStep()
        self._scoring_step = ScoringStep()
        self._retrieval_step = RetrievalStep()
        self._prompt_builder = PromptBuilder()
        self._llm_step = LLMStep(self._llm)
        self._persist_step = PersistStep()

    async def run(
        self,
        session_id: str,
        jd_text: str,
        resume_text: str | None,
        job_title: str | None,
        company_name: str | None,
    ) -> None:
        """Full analysis pipeline. Coordinates steps; handles errors by persisting error status."""
        logger.info("AnalysisEngine: starting", extra={"session_id": session_id})
        try:
            # Step 1: Embed JD chunks into VectorStore
            logger.info("AnalysisEngine: step 1 EmbeddingStep", extra={"session_id": session_id})
            jd_embeddings = await self._embedding_step.run(session_id, jd_text)

            keyword_score: float | None = None
            embedding_score: float | None = None
            resume_structure = None

            if resume_text:
                # Step 2: Keyword score
                logger.info("AnalysisEngine: step 2 ScoringStep.compute_keyword", extra={"session_id": session_id})
                keyword_score = self._scoring_step.compute_keyword(jd_text, resume_text)

                # Step 3: Embedding score
                logger.info("AnalysisEngine: step 3 ScoringStep.compute_embedding", extra={"session_id": session_id})
                embedding_score = self._scoring_step.compute_embedding(jd_embeddings, resume_text)

                # Step 4: Resume parsing
                logger.info("AnalysisEngine: step 4 ResumeParser", extra={"session_id": session_id})
                resume_structure = await self._resume_parser.parse(resume_text, session_id)

            # Step 5: RAG retrieval
            logger.info("AnalysisEngine: step 5 RetrievalStep", extra={"session_id": session_id})
            rag_chunks = self._retrieval_step.retrieve(session_id, resume_structure)

            # Step 6: Build prompt
            logger.info("AnalysisEngine: step 6 PromptBuilder", extra={"session_id": session_id})
            prompt = self._prompt_builder.build(
                jd_text, rag_chunks, resume_structure, job_title, company_name
            )

            # Step 7: LLM call with retry
            logger.info("AnalysisEngine: step 7 LLMStep", extra={"session_id": session_id})
            schema = await self._llm_step.call_with_retry(
                prompt, max_retries=3, session_id=session_id
            )

            # Step 8: Final match score (only when resume provided)
            match_score: float | None = None
            if resume_text:
                logger.info("AnalysisEngine: step 8 ScoringStep.compute_final", extra={"session_id": session_id})
                llm_score = schema.llm_score or 0.0
                match_score = self._scoring_step.compute_final(
                    keyword_score or 0.0, embedding_score or 0.0, llm_score
                )

            # Step 9: Persist results
            logger.info("AnalysisEngine: step 9 PersistStep.save_ready", extra={"session_id": session_id})
            await self._persist_step.save_ready(
                session_id, schema, keyword_score, embedding_score, match_score
            )

            logger.info("AnalysisEngine: complete", extra={"session_id": session_id})

        except (LLMExhaustedError, LLMTimeoutError) as exc:
            logger.error(
                "AnalysisEngine: LLM error: %s", exc, extra={"session_id": session_id}
            )
            await self._persist_step.save_error(session_id, str(exc))

        except Exception as exc:
            logger.error(
                "AnalysisEngine: unexpected error: %s", exc, extra={"session_id": session_id}
            )
            await self._persist_step.save_error(session_id, str(exc))
