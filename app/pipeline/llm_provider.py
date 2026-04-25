"""LLM provider abstraction supporting Groq and OpenAI backends."""

import asyncio

from app import config
from app.exceptions import LLMProviderError, LLMTimeoutError
from app.logger import get_logger

logger = get_logger(__name__)

_DEFAULT_MODELS = {
    "groq": "llama-3.3-70b-versatile",
    "openai": "gpt-4o-mini",
}


class LLMProvider:
    def __init__(
        self,
        provider: str | None = None,
        model: str | None = None,
        timeout: int | None = None,
    ) -> None:
        self.provider = (provider or config.LLM_PROVIDER or "groq").lower()
        self.timeout = timeout if timeout is not None else config.LLM_TIMEOUT_SECONDS
        self.model = model or config.LLM_MODEL or _DEFAULT_MODELS.get(self.provider, "")

        if self.provider == "groq":
            from groq import AsyncGroq
            self._client = AsyncGroq(api_key=config.GROQ_API_KEY)
        elif self.provider == "openai":
            from openai import AsyncOpenAI
            self._client = AsyncOpenAI(api_key=config.OPENAI_API_KEY)
        else:
            logger.error("Unsupported LLM provider: %s", self.provider)
            raise LLMProviderError(f"Unsupported LLM provider: {self.provider!r}")

    async def complete(self, messages: list[dict], response_format: str = "json") -> str:
        """Single interface for all LLM calls."""
        async def _call() -> str:
            try:
                resp = await self._client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.3,
                    max_tokens=4000,
                )
                return resp.choices[0].message.content
            except Exception as exc:
                raise LLMProviderError(f"LLM call failed: {exc}") from exc

        try:
            return await asyncio.wait_for(_call(), timeout=self.timeout)
        except asyncio.TimeoutError as exc:
            raise LLMTimeoutError(f"LLM call timed out after {self.timeout}s") from exc
