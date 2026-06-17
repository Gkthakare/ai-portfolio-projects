import logging
from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from app.memory.store import UserDocumentStore

logger = logging.getLogger(__name__)


class IngestionService:
    def __init__(self, store: UserDocumentStore) -> None:
        self._store = store

    def ingest_pdf_bytes(self, user_id: str, doc_id: str, data: bytes) -> int:
        try:
            reader = PdfReader(BytesIO(data), strict=False)
        except PdfReadError as e:
            logger.warning("PdfReadError doc_id=%s: %s", doc_id, e)
            raise ValueError(f"Could not read PDF (corrupt or unsupported): {e}") from e
        texts: list[str] = []
        for page in reader.pages:
            t = page.extract_text() or ""
            texts.append(t)
        full = "\n\n".join(texts)
        if not full.strip():
            logger.warning("No text extracted for doc_id=%s", doc_id)
        return self._store.ingest_pdf_text(user_id, doc_id, full)
