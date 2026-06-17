import logging
from typing import Iterable

from openai import OpenAI

logger = logging.getLogger(__name__)


class LLMService:
    """Thin wrapper so chat models can be swapped without touching routes."""

    def __init__(self, client: OpenAI, model: str) -> None:
        self._client = client
        self._model = model

    @property
    def model(self) -> str:
        return self._model

    def chat(self, system_prompt: str, history: Iterable[dict[str, str]], user_message: str) -> str:
        messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
        messages.extend(history)
        messages.append({"role": "user", "content": user_message})
        logger.debug("Calling chat model=%s with %d messages", self._model, len(messages))
        completion = self._client.chat.completions.create(
            model=self._model,
            messages=messages,
            temperature=0.8,
        )
        choice = completion.choices[0].message.content or ""
        return choice.strip()
