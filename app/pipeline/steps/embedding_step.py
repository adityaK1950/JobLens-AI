"""EmbeddingStep: chunk JD text, embed, and persist to VectorStore."""

from app.pipeline.embedder import Embedder
from app.pipeline.vector_store import VectorStore
from app.logger import get_logger

logger = get_logger(__name__)

_JOBLENS_TABLE = "joblens_sessions"

_embedder = Embedder()
_vector_store = VectorStore(table_name=_JOBLENS_TABLE)


class EmbeddingStep:
    async def run(self, session_id: str, jd_text: str) -> list[list[float]]:
        """Chunk JD text, embed chunks, persist to VectorStore. Returns embedding vectors."""
        logger.info("EmbeddingStep: chunking JD text", extra={"session_id": session_id})
        chunks = _embedder.chunk(jd_text)
        embeddings = _embedder.embed(chunks)
        _vector_store.persist(doc_id=session_id, chunks=chunks, embeddings=embeddings)
        logger.info(
            "EmbeddingStep complete: %d chunks persisted",
            len(chunks),
            extra={"session_id": session_id},
        )
        return embeddings
