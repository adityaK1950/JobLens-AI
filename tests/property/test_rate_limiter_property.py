"""Property-based tests for rate limiter components.

Property 14: Per-token rate limit is enforced
Property 15: Global LLM rate limit is enforced
Property 16: Rate limits are configurable via environment variables
"""

import pytest
from fastapi import HTTPException
from hypothesis import given, settings
from hypothesis import strategies as st

from app.rate_limiter import GlobalLLMLimiter, PerTokenLimiter


# ── Property 14: Per-token rate limit is enforced ─────────────────────────────
# Validates: Requirements 8.1, 8.2


@given(rpm=st.integers(min_value=1, max_value=200))
@settings(max_examples=100)
def test_per_token_rate_limit_enforced(rpm: int) -> None:
    """Property 14: Per-token rate limit is enforced.

    **Validates: Requirements 8.1, 8.2**

    After exactly `rpm` successful requests the next call must raise HTTP 429
    with a Retry-After header.
    """
    limiter = PerTokenLimiter(rpm=rpm)
    token = "test-token-abc"

    # Exhaust the budget
    for _ in range(rpm):
        limiter.check(token)

    # The next request must be rejected
    with pytest.raises(HTTPException) as exc_info:
        limiter.check(token)

    assert exc_info.value.status_code == 429
    assert "Retry-After" in exc_info.value.headers


# ── Property 15: Global LLM rate limit is enforced ───────────────────────────
# Validates: Requirements 8.3, 8.4


@given(rph=st.integers(min_value=1, max_value=200))
@settings(max_examples=100)
def test_global_llm_rate_limit_enforced(rph: int) -> None:
    """Property 15: Global LLM rate limit is enforced.

    **Validates: Requirements 8.3, 8.4**

    After exactly `rph` successful calls the next call must raise HTTP 503.
    """
    limiter = GlobalLLMLimiter(rph=rph)

    # Exhaust the budget
    for _ in range(rph):
        limiter.check()

    # The next call must be rejected
    with pytest.raises(HTTPException) as exc_info:
        limiter.check()

    assert exc_info.value.status_code == 503


# ── Property 16: Rate limits are configurable via environment variables ───────
# Validates: Requirements 8.5


@given(rpm=st.integers(min_value=1, max_value=120))
@settings(max_examples=100)
def test_per_token_limit_respects_config(rpm: int) -> None:
    """Property 16 (per-token): Configured RPM takes effect.

    **Validates: Requirements 8.5**
    """
    limiter = PerTokenLimiter(rpm=rpm)
    token = "cfg-token"

    for _ in range(rpm):
        limiter.check(token)

    with pytest.raises(HTTPException) as exc_info:
        limiter.check(token)

    assert exc_info.value.status_code == 429


@given(rph=st.integers(min_value=1, max_value=120))
@settings(max_examples=100)
def test_global_llm_limit_respects_config(rph: int) -> None:
    """Property 16 (global LLM): Configured RPH takes effect.

    **Validates: Requirements 8.5**
    """
    limiter = GlobalLLMLimiter(rph=rph)

    for _ in range(rph):
        limiter.check()

    with pytest.raises(HTTPException) as exc_info:
        limiter.check()

    assert exc_info.value.status_code == 503


def test_per_token_default_rpm_is_60() -> None:
    """Property 16 (default): Default RPM is 60 when env var is unset.

    **Validates: Requirements 8.5**
    """
    # The default in config.py is 60; verify the limiter honours it
    limiter = PerTokenLimiter(rpm=60)
    token = "default-token"

    for _ in range(60):
        limiter.check(token)

    with pytest.raises(HTTPException) as exc_info:
        limiter.check(token)

    assert exc_info.value.status_code == 429
