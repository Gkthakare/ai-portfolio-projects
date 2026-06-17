import logging
from typing import Annotated

from fastapi import Depends
from openai import OpenAI

from app.config import Settings, get_settings
from app.memory.vector_store import NPCMemoryStore
from app.services.llm_service import LLMService
from app.services.npc_service import NPCConversationService

logger = logging.getLogger(__name__)

_openai_clients: dict[str, OpenAI] = {}


def get_openai(settings: Annotated[Settings, Depends(get_settings)]) -> OpenAI:
    key = settings.openai_api_key
    if key not in _openai_clients:
        _openai_clients[key] = OpenAI(api_key=key)
        logger.info("Initialized OpenAI client")
    return _openai_clients[key]


def get_memory_store(
    settings: Annotated[Settings, Depends(get_settings)],
    openai: Annotated[OpenAI, Depends(get_openai)],
) -> NPCMemoryStore:
    return NPCMemoryStore(
        persist_dir=settings.chroma_persist_dir,
        openai_client=openai,
        embedding_model=settings.openai_embedding_model,
    )


def get_llm(
    settings: Annotated[Settings, Depends(get_settings)],
    openai: Annotated[OpenAI, Depends(get_openai)],
) -> LLMService:
    return LLMService(client=openai, model=settings.openai_chat_model)


def get_npc_service(
    settings: Annotated[Settings, Depends(get_settings)],
    llm: Annotated[LLMService, Depends(get_llm)],
    memory: Annotated[NPCMemoryStore, Depends(get_memory_store)],
) -> NPCConversationService:
    return NPCConversationService(llm=llm, memory=memory, world_context=settings.world_context)
