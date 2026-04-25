"""Async database session factory and dependency."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import DATABASE_URL
from app.db.models import Base

# Use connection pooling for PostgreSQL; SQLite doesn't support it
_is_postgres = DATABASE_URL.startswith("postgresql")

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    # PostgreSQL pool settings — ignored by SQLite
    pool_size=10 if _is_postgres else 1,
    max_overflow=20 if _is_postgres else 0,
    pool_pre_ping=True,          # Detect stale connections
    pool_recycle=1800,           # Recycle connections every 30 min
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@asynccontextmanager
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Async context manager that yields a database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def init_db() -> None:
    """Create all tables if they don't exist. Called at application startup.

    In production, prefer running Alembic migrations instead of relying
    on this function to create tables.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
