"""RetrievalStep: fetch JD and resume chunks from VectorStore for RAG context."""

from app.pipeline.vector_store import VectorStore
from app.pipeline.resume_parser import ResumeStructure
from app.logger import get_logger

logger = get_logger(__name__)

_JOBLENS_TABLE = "joblens_sessions"
_EMBEDDING_DIM = 384  # sentence-transformers all-MiniLM-L6-v2 dimension

_vector_store = VectorStore(table_name=_JOBLENS_TABLE)


class RetrievalStep:
    def retrieve(self, session_id: str, resume_structure: ResumeStructure | None) -> dict:
        """Fetch top 5 JD chunks + top 3 resume chunks from VectorStore.

        Uses a zero-vector query to retrieve all available chunks for the session
        (LanceDB returns nearest neighbours; zeros gives a neutral query).
        """
        logger.info("RetrievalStep: retrieving chunks", extra={"session_id": session_id})

        zeros = [0.0] * _EMBEDDING_DIM
        jd_chunks = _vector_store.retrieve(doc_id=session_id, query_embedding=zeros, k=5)

        resume_chunks: list[str] = []
        if resume_structure and resume_structure.raw_chunks:
            resume_chunks = _vector_store.retrieve(
                doc_id=session_id + "_resume",
                query_embedding=zeros,
                k=3,
            )

        logger.info(
            "RetrievalStep complete: %d JD chunks, %d resume chunks",
            len(jd_chunks),
            len(resume_chunks),
            extra={"session_id": session_id},
        )
        return {"jd_chunks": jd_chunks, "resume_chunks": resume_chunks}
