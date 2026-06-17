import logging
from typing import Annotated

from fastapi import Depends
from openai import OpenAI

from app.config import Settings, get_settings
from app.memory.store import UserDocumentStore
from app.services.ingestion import IngestionService
from app.services.rag_chat import RAGChatService

logger = logging.getLogger(__name__)
_clients: dict[str, OpenAI] = {}


def get_openai(settings: Annotated[Settings, Depends(get_settings)]) -> OpenAI:
    k = settings.openai_api_key
    if k not in _clients:
        _clients[k] = OpenAI(api_key=k)
    return _clients[k]


def get_store(
    settings: Annotated[Settings, Depends(get_settings)],
    openai: Annotated[OpenAI, Depends(get_openai)],
) -> UserDocumentStore:
    return UserDocumentStore(
        persist_dir=settings.chroma_persist_dir,
        openai_client=openai,
        embedding_model=settings.openai_embedding_model,
    )


def get_ingestion(
    store: Annotated[UserDocumentStore, Depends(get_store)],
) -> IngestionService:
    return IngestionService(store)


def get_rag(
    settings: Annotated[Settings, Depends(get_settings)],
    openai: Annotated[OpenAI, Depends(get_openai)],
    store: Annotated[UserDocumentStore, Depends(get_store)],
) -> RAGChatService:
    return RAGChatService(openai=openai, store=store, chat_model=settings.openai_chat_model)
