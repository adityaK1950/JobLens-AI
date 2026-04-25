"""FastAPI application entry point for JobLens AI."""

import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import BackgroundTasks, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.analysis import router as analysis_router
from app.api.chat import router as chat_router
from app.api.documents import router as documents_router
from app.db.session import init_db
from app.logger import get_logger
from app.session_manager import session_manager
from app.startup import recover_stuck_jobs

logger = get_logger(__name__)

_expire_task: asyncio.Task | None = None


async def _periodic_expire(interval_seconds: int = 300) -> None:
    """Periodically expire idle chat sessions every 5 minutes."""
    while True:
        await asyncio.sleep(interval_seconds)
        session_manager.expire_idle()
        logger.info("Idle session expiry run complete")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    global _expire_task

    # Startup
    logger.info("JobLens AI starting up")
    await init_db()

    _expire_task = asyncio.create_task(_periodic_expire())

    background_tasks = BackgroundTasks()
    await recover_stuck_jobs(background_tasks)
    # Run recovered tasks directly during startup
    await background_tasks()

    yield

    # Shutdown
    if _expire_task is not None:
        _expire_task.cancel()
        try:
            await _expire_task
        except asyncio.CancelledError:
            pass
    logger.info("JobLens AI shut down")


app = FastAPI(title="JobLens AI", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents_router)
app.include_router(chat_router)
app.include_router(analysis_router)


@app.get("/health")
async def health() -> dict:
    """Liveness probe — no auth required."""
    return {"status": "healthy"}
