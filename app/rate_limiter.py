"""Rate limiters for per-token and global LLM request throttling."""

import time
from collections import deque

from fastapi import HTTPException

from app import config
from app.logger import get_logger

logger = get_logger(__name__)


class PerTokenLimiter:
    """Sliding-window rate limiter keyed by API token.

    Tracks request timestamps per token in a deque and enforces a
    configurable requests-per-minute (RPM) ceiling.
    """

    def __init__(self, rpm: int | None = None) -> None:
        self._rpm = rpm if rpm is not None else config.RATE_LIMIT_RPM
        self._windows: dict[str, deque[float]] = {}

    def check(self, token: str) -> None:
        """Raise HTTP 429 with Retry-After header if the token has exceeded RPM."""
        now = time.monotonic()
        window_start = now - 60.0

        if token not in self._windows:
            self._windows[token] = deque()

        dq = self._windows[token]

        # Evict timestamps outside the 1-minute window
        while dq and dq[0] <= window_start:
            dq.popleft()

        if len(dq) >= self._rpm:
            # Oldest timestamp tells us when the window will free up
            retry_after = int(dq[0] - window_start) + 1
            logger.warning("Per-token rate limit exceeded", extra={"token_prefix": token[:8]})
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Try again later.",
                headers={"Retry-After": str(retry_after)},
            )

        dq.append(now)


class GlobalLLMLimiter:
    """Token-bucket rate limiter for outbound LLM calls.

    Enforces a global requests-per-hour (RPH) ceiling across all tokens.
    """

    def __init__(self, rph: int | None = None) -> None:
        self._rph = rph if rph is not None else config.RATE_LIMIT_LLM_RPH
        self._window: deque[float] = deque()

    def check(self) -> None:
        """Raise HTTP 503 if the global LLM call budget for the hour is exhausted."""
        now = time.monotonic()
        window_start = now - 3600.0

        while self._window and self._window[0] <= window_start:
            self._window.popleft()

        if len(self._window) >= self._rph:
            logger.warning("Global LLM rate limit exceeded")
            raise HTTPException(
                status_code=503,
                detail="LLM capacity temporarily exhausted. Try again later.",
            )

        self._window.append(now)


# Singleton instances
per_token_limiter = PerTokenLimiter()
global_llm_limiter = GlobalLLMLimiter()
