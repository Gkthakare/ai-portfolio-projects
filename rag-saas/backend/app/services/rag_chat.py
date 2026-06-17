import logging

from openai import OpenAI

from app.memory.store import UserDocumentStore

logger = logging.getLogger(__name__)


class RAGChatService:
    def __init__(self, openai: OpenAI, store: UserDocumentStore, chat_model: str) -> None:
        self._openai = openai
        self._store = store
        self._chat_model = chat_model

    def answer(self, user_id: str, message: str, top_k: int) -> tuple[str, int]:
        chunks = self._store.query_user(user_id, message, k=top_k)
        context = "\n\n".join(f"[{i+1}] {c}" for i, c in enumerate(chunks)) or "No document context."
        system = (
            "You are a helpful assistant answering questions using ONLY the provided context excerpts. "
            "If the answer is not in the context, say you do not have enough information from the uploaded PDFs."
        )
        user = f"Context:\n{context}\n\nQuestion: {message}"
        completion = self._openai.chat.completions.create(
            model=self._chat_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.2,
        )
        ans = (completion.choices[0].message.content or "").strip()
        logger.info("user=%s chunks_used=%d", user_id, len(chunks))
        return ans, len(chunks)
