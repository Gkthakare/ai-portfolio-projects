import logging
from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import get_memory_store, get_npc_service
from app.memory.vector_store import NPCMemoryStore
from app.models.schemas import ChatRequest, ChatResponse, MemoryStoreRequest
from app.services.npc_service import NPCConversationService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def npc_chat(
    body: ChatRequest,
    svc: Annotated[NPCConversationService, Depends(get_npc_service)],
) -> ChatResponse:
    reply, used = svc.chat(body.npc_id, body.message, body.store_memory)
    return ChatResponse(npc_id=body.npc_id, reply=reply, memories_used=used)


@router.post("/memory")
def add_memory(
    body: MemoryStoreRequest,
    store: Annotated[NPCMemoryStore, Depends(get_memory_store)],
) -> dict[str, str]:
    mid = store.add_memory(body.npc_id, body.text)
    return {"memory_id": mid}
