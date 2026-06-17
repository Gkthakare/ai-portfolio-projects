import logging
from collections import defaultdict
from collections.abc import MutableSequence

from app.memory.vector_store import NPCMemoryStore
from app.models.npc_profile import get_npc_or_default
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)


class NPCConversationService:
    def __init__(self, llm: LLMService, memory: NPCMemoryStore, world_context: str) -> None:
        self._llm = llm
        self._memory = memory
        self._world_context = world_context
        self._history: dict[str, MutableSequence[dict[str, str]]] = defaultdict(list)

    def _build_system_prompt(self, npc_id: str, memory_context: str) -> str:
        npc = get_npc_or_default(npc_id)
        memory_block = memory_context.strip() or "No prior notable memories."
        return (
            f"You are {npc.name}, an NPC in a video game.\n"
            f"Personality: {npc.personality_traits}\n"
            f"Backstory: {npc.backstory}\n"
            f"World: {self._world_context}\n"
            f"Relevant memories from past interactions:\n{memory_block}\n"
            "Stay in character. Keep replies concise (2-5 sentences) unless the player asks for detail."
        )

    def chat(self, npc_id: str, message: str, store_memory: bool) -> tuple[str, int]:
        memories = self._memory.query_relevant(npc_id, message, k=4)
        memory_context = "\n".join(f"- {m}" for m in memories)
        system = self._build_system_prompt(npc_id, memory_context)
        history = list(self._history[npc_id])
        reply = self._llm.chat(system, history, message)
        self._history[npc_id].append({"role": "user", "content": message})
        self._history[npc_id].append({"role": "assistant", "content": reply})
        if store_memory:
            summary = f"Player said: {message}\n{self._llm.model} reply: {reply}"
            self._memory.add_memory(npc_id, summary)
        logger.info("npc_id=%s memories_used=%d", npc_id, len(memories))
        return reply, len(memories)
