"""LLMStep: call LLMProvider, parse and validate response, retry on failure."""

import json

from app.pipeline.llm_provider import LLMProvider
from app.pipeline.schemas import AnalysisSchema
from app.exceptions import LLMExhaustedError, LLMTimeoutError
from app.logger import get_logger

logger = get_logger(__name__)


class LLMStep:
    def __init__(self, llm_provider: LLMProvider) -> None:
        self._llm = llm_provider

    async def call_with_retry(
        self, prompt: str, max_retries: int = 3, session_id: str = ""
    ) -> AnalysisSchema:
        """Call LLMProvider, parse JSON, validate against AnalysisSchema.

        Retries up to max_retries times on validation failure.
        Raises LLMExhaustedError after exhausting retries.
        Raises LLMTimeoutError immediately on timeout (no retry).
        """
        last_error: Exception | None = None

        for attempt in range(1, max_retries + 1):
            try:
                logger.info(
                    "LLMStep: attempt %d/%d",
                    attempt,
                    max_retries,
                    extra={"session_id": session_id},
                )
                raw = await self._llm.complete([{"role": "user", "content": prompt}])

                # Strip markdown code fences if present
                content = raw.strip()
                if "```json" in content:
                    content = content.split("```json", 1)[1].split("```", 1)[0].strip()
                elif "```" in content:
                    content = content.split("```", 1)[1].split("```", 1)[0].strip()

                data = json.loads(content)
                schema = AnalysisSchema(**data)
                logger.info(
                    "LLMStep: response validated on attempt %d",
                    attempt,
                    extra={"session_id": session_id},
                )
                return schema

            except LLMTimeoutError:
                # Do not retry on timeout — propagate immediately
                raise

            except Exception as exc:
                last_error = exc
                logger.warning(
                    "LLMStep: attempt %d failed: %s",
                    attempt,
                    exc,
                    extra={"session_id": session_id},
                )

        raise LLMExhaustedError(
            f"LLM failed after {max_retries} attempts: {last_error}"
        )
