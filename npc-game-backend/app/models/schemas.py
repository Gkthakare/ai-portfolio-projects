from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    npc_id: str = Field(..., examples=["guard_1"])
    message: str = Field(..., min_length=1, examples=["Who goes there?"])
    store_memory: bool = Field(
        default=True,
        description="If true, persist a memory embedding for this exchange (assistant reply summarized).",
    )


class ChatResponse(BaseModel):
    npc_id: str
    reply: str
    memories_used: int


class MemoryStoreRequest(BaseModel):
    npc_id: str
    text: str = Field(..., min_length=1, description="Free-form memory to store for this NPC.")
