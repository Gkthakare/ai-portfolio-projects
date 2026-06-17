import logging
from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import get_rag
from app.models.schemas import ChatRequest, ChatResponse
from app.services.rag_chat import RAGChatService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/{user_id}/chat", response_model=ChatResponse)
def chat(
    user_id: str,
    body: ChatRequest,
    rag: Annotated[RAGChatService, Depends(get_rag)],
) -> ChatResponse:
    answer, n = rag.answer(user_id, body.message, body.top_k)
    return ChatResponse(answer=answer, chunks_used=n)
