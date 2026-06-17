import json
import logging
import os
import uuid
from pathlib import Path

import numpy as np
from openai import OpenAI

logger = logging.getLogger(__name__)


def _cosine_topk(
    query: np.ndarray,
    matrix: np.ndarray,
    mask: np.ndarray,
    k: int,
) -> list[int]:
    if matrix.shape[0] == 0:
        return []
    qn = np.linalg.norm(query) + 1e-10
    mn = np.linalg.norm(matrix, axis=1) + 1e-10
    sims = (matrix @ query) / (mn * qn)
    sims = np.where(mask, sims, -np.inf)
    k = min(k, int(np.sum(np.isfinite(sims))))
    if k <= 0:
        return []
    # argpartition for top-k without full sort
    idx = np.argpartition(-sims, k - 1)[:k]
    idx = idx[np.argsort(-sims[idx])]
    return [int(i) for i in idx if np.isfinite(sims[i])]


class NPCMemoryStore:
    """OpenAI embeddings + NumPy cosine similarity, persisted to disk (no Chroma / no MSVC build)."""

    def __init__(
        self,
        persist_dir: str,
        openai_client: OpenAI,
        embedding_model: str,
        collection_name: str = "npc_memories",
    ) -> None:
        self._dir = Path(persist_dir)
        self._dir.mkdir(parents=True, exist_ok=True)
        self._openai = openai_client
        self._embedding_model = embedding_model
        self._stem = collection_name
        self._npy = self._dir / f"{collection_name}.embeddings.npy"
        self._jsonl = self._dir / f"{collection_name}.rows.jsonl"
        self._ids: list[str] = []
        self._npc_ids: list[str] = []
        self._texts: list[str] = []
        self._matrix: np.ndarray | None = None
        self._load()

    def _load(self) -> None:
        if not self._npy.exists() or not self._jsonl.exists():
            self._matrix = None
            return
        self._matrix = np.load(self._npy)
        self._ids.clear()
        self._npc_ids.clear()
        self._texts.clear()
        with self._jsonl.open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                row = json.loads(line)
                self._ids.append(row["id"])
                self._npc_ids.append(row["npc_id"])
                self._texts.append(row["text"])
        if self._matrix is not None and self._matrix.shape[0] != len(self._ids):
            logger.warning("Embedding file out of sync with metadata; resetting store")
            self._matrix = None
            self._ids.clear()
            self._npc_ids.clear()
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
                    json.dumps({"id": self._ids[i], "npc_id": self._npc_ids[i], "text": self._texts[i]}, ensure_ascii=False)
                    + "\n"
                )
        os.replace(tmp_jsonl, self._jsonl)

    def _embed(self, texts: list[str]) -> np.ndarray:
        resp = self._openai.embeddings.create(model=self._embedding_model, input=texts)
        return np.array([d.embedding for d in resp.data], dtype=np.float32)

    def add_memory(self, npc_id: str, text: str) -> str:
        memory_id = str(uuid.uuid4())
        vec = self._embed([text])
        if self._matrix is None or self._matrix.shape[0] == 0:
            self._matrix = vec
        else:
            if vec.shape[1] != self._matrix.shape[1]:
                raise ValueError("Embedding dimension mismatch")
            self._matrix = np.vstack([self._matrix, vec])
        self._ids.append(memory_id)
        self._npc_ids.append(npc_id)
        self._texts.append(text)
        self._save()
        logger.info("Stored memory for npc_id=%s id=%s", npc_id, memory_id)
        return memory_id

    def query_relevant(self, npc_id: str, query: str, k: int = 4) -> list[str]:
        if self._matrix is None or self._matrix.shape[0] == 0:
            return []
        q = self._embed([query])[0]
        mask = np.array([n == npc_id for n in self._npc_ids], dtype=bool)
        idxs = _cosine_topk(q, self._matrix, mask, k)
        return [self._texts[i] for i in idxs]
