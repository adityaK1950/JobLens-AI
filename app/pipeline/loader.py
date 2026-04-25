"""Document text extraction for DocMind AI."""

from pathlib import Path

import pypdf

from app.exceptions import LoaderError
from app.logger import get_logger

logger = get_logger(__name__)

SUPPORTED_MIME_TYPES = {"application/pdf", "text/plain", "text/markdown"}


class Loader:
    """Extracts plain text from supported document types."""

    def extract_text(self, file_path: Path, mime_type: str) -> str:
        if mime_type not in SUPPORTED_MIME_TYPES:
            raise LoaderError(f"Unsupported MIME type: {mime_type}")

        logger.info("Extracting text", extra={"file": str(file_path), "mime_type": mime_type})

        try:
            if mime_type == "application/pdf":
                return self._extract_pdf(file_path)
            else:
                return self._extract_text_file(file_path)
        except LoaderError:
            raise
        except Exception as exc:
            raise LoaderError(f"Failed to extract text from {file_path}: {exc}") from exc

    def _extract_pdf(self, file_path: Path) -> str:
        try:
            reader = pypdf.PdfReader(str(file_path))
            pages = [page.extract_text() or "" for page in reader.pages]
            return "\n".join(pages)
        except Exception as exc:
            raise LoaderError(f"Failed to read PDF {file_path}: {exc}") from exc

    def _extract_text_file(self, file_path: Path) -> str:
        try:
            return file_path.read_text(encoding="utf-8")
        except Exception as exc:
            raise LoaderError(f"Failed to read file {file_path}: {exc}") from exc
