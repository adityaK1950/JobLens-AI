"""Text chunking and embedding for DocMind AI — uses local sentence-transformers."""

from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

from app import config
from app.logger import get_logger

logger = get_logger(__name__)

# Lazy singleton — loaded on first use
_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        logger.info("Loading embedding model: %s", config.EMBEDDING_MODEL)
        _model = SentenceTransformer(config.EMBEDDING_MODEL)
    return _model


class Embedder:
    """Handles text chunking and local embedding generation."""

    def __init__(self) -> None:
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
        )

    def chunk(self, text: str) -> list[str]:
        chunks = self.splitter.split_text(text)
        logger.info("Split text into %d chunks", len(chunks))
        return chunks

    def embed(self, chunks: list[str]) -> list[list[float]]:
        model = _get_model()
        vectors = model.encode(chunks, show_progress_bar=False)
        logger.info("Generated embeddings for %d chunks", len(chunks))
        return [v.tolist() for v in vectors]
