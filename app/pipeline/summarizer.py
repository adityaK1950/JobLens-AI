"""Summarizer pipeline component for DocMind AI — uses Groq LLM."""

import json

from langchain_groq import ChatGroq
from pydantic import BaseModel

from app import config
from app.exceptions import LLMTimeoutError
from app.logger import get_logger

logger = get_logger(__name__)

_PROMPT = """You are a document summarizer. Given the text below, respond with ONLY valid JSON matching this schema:
{{
  "summary": "<concise summary of the document>",
  "key_points": ["<point 1>", "<point 2>", "..."],
  "faqs": [{{"question": "<q>", "answer": "<a>"}}, ...]
}}

Text:
{text}"""


class SummaryResult(BaseModel):
    summary: str
    key_points: list[str]
    faqs: list[dict[str, str]]


class Summarizer:
    def __init__(self) -> None:
        self._llm = ChatGroq(
            model=config.LLM_MODEL,
            api_key=config.GROQ_API_KEY,
            timeout=config.LLM_TIMEOUT_SECONDS,
        )

    def summarize(self, text: str) -> SummaryResult:
        # Truncate to avoid token limits
        truncated = text[:6000]
        try:
            response = self._llm.invoke(_PROMPT.format(text=truncated))
        except TimeoutError as exc:
            raise LLMTimeoutError("LLM call timed out during summarization") from exc

        raw = response.content if hasattr(response, "content") else str(response)

        # Strip markdown code fences if present
        if "```" in raw:
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]

        try:
            data = json.loads(raw.strip())
            return SummaryResult(**data)
        except Exception as exc:
            logger.error("Failed to parse summarizer response: %s", exc)
            return SummaryResult(
                summary="Summary unavailable.",
                key_points=[],
                faqs=[],
            )
