"""Shared fixtures for JobLens integration tests."""

from __future__ import annotations

import os

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Provide a dummy key so config validation doesn't exit
os.environ.setdefault("GROQ_API_KEY", "test-key")

TEST_DB_URL = "sqlite+aiosqlite:///./test_joblens.db"


@pytest_asyncio.fixture
async def client():
    """AsyncClient wired to the FastAPI app with a test SQLite DB and auth disabled."""
    import app.config as config_module
    import app.db.session as db_session_module
    from app.db.models import Base
    from app.main import app

    # Build a fresh test engine and session factory
    test_engine = create_async_engine(TEST_DB_URL, echo=False)
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    test_session_factory = async_sessionmaker(
        bind=test_engine, class_=AsyncSession, expire_on_commit=False
    )

    # Swap in test engine/session and disable auth
    original_engine = db_session_module.engine
    original_factory = db_session_module.AsyncSessionLocal
    original_debug = config_module.DEBUG
    original_token = config_module.API_TOKEN

    db_session_module.engine = test_engine
    db_session_module.AsyncSessionLocal = test_session_factory
    config_module.DEBUG = True
    config_module.API_TOKEN = None

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as ac:
            yield ac
    finally:
        db_session_module.engine = original_engine
        db_session_module.AsyncSessionLocal = original_factory
        config_module.DEBUG = original_debug
        config_module.API_TOKEN = original_token

        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
        await test_engine.dispose()
