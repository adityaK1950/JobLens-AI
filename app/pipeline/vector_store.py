"""LanceDB-backed vector store for DocMind AI document chunks."""

from __future__ import annotations

import lancedb

from app import config
from app.logger import get_logger

logger = get_logger(__name__)

_DEFAULT_TABLE_NAME = "docmind_documents"


class VectorStore:
    """Persist, retrieve, and delete document chunk embeddings via LanceDB."""

    def __init__(self, table_name: str = _DEFAULT_TABLE_NAME) -> None:
        self._table_name = table_name

    def _get_table(self):
        db = lancedb.connect(config.LANCE_DIR)
        try:
            return db.open_table(self._table_name)
        except Exception:
            return None

    def persist(
        self,
        doc_id: str,
        chunks: list[str],
        embeddings: list[list[float]],
    ) -> None:
        """Store chunks and their embeddings in the shared LanceDB table."""
        if not chunks or not embeddings:
            logger.warning("persist called with empty chunks or embeddings", extra={"document_id": doc_id})
            return

        rows = [
            {"document_id": doc_id, "text": text, "vector": vector}
            for text, vector in zip(chunks, embeddings)
        ]

        db = lancedb.connect(config.LANCE_DIR)
        try:
            table = db.open_table(self._table_name)
            table.add(rows)
        except Exception:
            db.create_table(self._table_name, data=rows)

        logger.info(
            "Persisted %d chunks for document %s",
            len(chunks),
            doc_id,
            extra={"document_id": doc_id},
        )

    def retrieve(
        self,
        doc_id: str,
        query_embedding: list[float],
        k: int = 4,
    ) -> list[str]:
        """Return the top-k most similar chunk texts for the given document."""
        table = self._get_table()
        if table is None:
            logger.warning("Table not found during retrieve", extra={"document_id": doc_id})
            return []

        results = (
            table.search(query_embedding)
            .where(f"document_id = '{doc_id}'")
            .limit(k)
            .to_list()
        )
        texts = [row["text"] for row in results]
        logger.info(
            "Retrieved %d chunks for document %s",
            len(texts),
            doc_id,
            extra={"document_id": doc_id},
        )
        return texts

    def delete(self, doc_id: str) -> None:
        """Remove all rows belonging to the given document."""
        table = self._get_table()
        if table is None:
            logger.warning("Table not found during delete", extra={"document_id": doc_id})
            return

        table.delete(f"document_id = '{doc_id}'")
        logger.info(
            "Deleted all chunks for document %s",
            doc_id,
            extra={"document_id": doc_id},
        )
