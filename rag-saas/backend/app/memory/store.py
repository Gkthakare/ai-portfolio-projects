import json
import logging
import os
import uuid
from pathlib import Path
import numpy as np
from openai import OpenAI

logger = logging.getLogger(__name__)


def chunk_text(text: str, max_chars: int = 1200, overlap: int = 200) -> list[str]:
    text = text.replace("\r\n", "\n").strip()
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        piece = text[start:end]
        chunks.append(piece)
        if end == len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks


def _cosine_topk(query: np.ndarray, matrix: np.ndarray, mask: np.ndarray, k: int) -> list[int]:
    if matrix.shape[0] == 0:
        return []
    qn = np.linalg.norm(query) + 1e-10
    mn = np.linalg.norm(matrix, axis=1) + 1e-10
    sims = (matrix @ query) / (mn * qn)
    sims = np.where(mask, sims, -np.inf)
    k = min(k, int(np.sum(np.isfinite(sims))))
    if k <= 0:
        return []
    idx = np.argpartition(-sims, k - 1)[:k]
    idx = idx[np.argsort(-sims[idx])]
    return [int(i) for i in idx if np.isfinite(sims[i])]


class UserDocumentStore:
    """OpenAI embeddings + NumPy cosine similarity per user_id (no Chroma / no MSVC build)."""

    def __init__(
        self,
        persist_dir: str,
        openai_client: OpenAI,
        embedding_model: str,
        collection_name: str = "rag_documents",
    ) -> None:
        self._dir = Path(persist_dir)
        self._dir.mkdir(parents=True, exist_ok=True)
        self._openai = openai_client
        self._embedding_model = embedding_model
        self._stem = collection_name
        self._npy = self._dir / f"{collection_name}.embeddings.npy"
        self._jsonl = self._dir / f"{collection_name}.rows.jsonl"
        self._ids: list[str] = []
        self._user_ids: list[str] = []
        self._doc_ids: list[str] = []
        self._texts: list[str] = []
        self._matrix: np.ndarray | None = None
        self._load()

    def _load(self) -> None:
        if not self._npy.exists() or not self._jsonl.exists():
            self._matrix = None
            return
        self._matrix = np.load(self._npy)
        self._ids.clear()
        self._user_ids.clear()
        self._doc_ids.clear()
        self._texts.clear()
        with self._jsonl.open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                row = json.loads(line)
                self._ids.append(row["id"])
                self._user_ids.append(row["user_id"])
                self._doc_ids.append(row["doc_id"])
                self._texts.append(row["text"])
        if self._matrix is not None and self._matrix.shape[0] != len(self._ids):
            logger.warning("Embedding file out of sync with metadata; resetting store")
            self._matrix = None
            self._ids.clear()
            self._user_ids.clear()
            self._doc_ids.clear()
            self._texts.clear()

    def _save(self) -> None:
        if self._matrix is None or self._matrix.shape[0] == 0:
            for p in (self._npy, self._jsonl):
                if p.exists():
                    p.unlink()
            return
        tmp_npy = self._dir / f"{self._stem}.embeddings.part.npy"
        tmp_jsonl = self._dir / f"{self._stem}.rows.part.jsonl"
        np.save(tmp_npy, self._matrix)
        os.replace(tmp_npy, self._npy)
        with tmp_jsonl.open("w", encoding="utf-8") as out:
            for i in range(len(self._ids)):
                out.write(
                    json.dumps(
                        {
                            "id": self._ids[i],
                            "user_id": self._user_ids[i],
                            "doc_id": self._doc_ids[i],
                            "text": self._texts[i],
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )
        os.replace(tmp_jsonl, self._jsonl)

    def _embed(self, texts: list[str], batch_size: int = 32) -> np.ndarray:
        """Batch embeddings to stay within OpenAI request limits on large PDFs."""
        if not texts:
            raise ValueError("empty texts for embedding")
        batches: list[np.ndarray] = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            resp = self._openai.embeddings.create(model=self._embedding_model, input=batch)
            batches.append(np.array([d.embedding for d in resp.data], dtype=np.float32))
        return np.vstack(batches)

    def ingest_pdf_text(self, user_id: str, doc_id: str, full_text: str) -> int:
        parts = chunk_text(full_text)
        if not parts:
            return 0
        embeddings = self._embed(parts)
        if self._matrix is None or self._matrix.shape[0] == 0:
            self._matrix = embeddings
        else:
            if embeddings.shape[1] != self._matrix.shape[1]:
                raise ValueError("Embedding dimension mismatch")
            self._matrix = np.vstack([self._matrix, embeddings])
        for i, piece in enumerate(parts):
            mid = str(uuid.uuid4())
            self._ids.append(mid)
            self._user_ids.append(user_id)
            self._doc_ids.append(doc_id)
            self._texts.append(piece)
        self._save()
        logger.info("Ingested user=%s doc=%s chunks=%d", user_id, doc_id, len(parts))
        return len(parts)

    def query_user(self, user_id: str, query: str, k: int) -> list[str]:
        if self._matrix is None or self._matrix.shape[0] == 0:
            return []
        q = self._embed([query])[0]
        mask = np.array([u == user_id for u in self._user_ids], dtype=bool)
        idxs = _cosine_topk(q, self._matrix, mask, k)
        return [self._texts[i] for i in idxs]
