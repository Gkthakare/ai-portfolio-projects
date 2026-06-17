# README draft — AI-powered RPG (NPC + memory + Unity)

Use this as a starting point for a GitHub README (trim or expand to match your game).

## Elevator pitch

Real-time RPG dialogue powered by **LLM-driven NPCs**, **vector memory** for long-term recall, and a **Unity** client talking to a **FastAPI** backend. Designed as a modular reference architecture for narrative games and interactive fiction.

## Features

- Per-NPC **personality and backstory** injected into system prompts
- **Semantic memory** (Chroma + OpenAI embeddings) scoped per character
- **Conversation history** for multi-turn interactions
- **Unity** integration via HTTP JSON API
- Swap models via configuration without rewriting game logic

## Text-based architecture

```
┌─────────────┐      POST /npc/chat       ┌──────────────────┐
│ Unity Client│ ───────────────────────►│ FastAPI NPC API  │
│  (TMP UI)   │◄─────────────────────── │  LLM + Memory    │
└─────────────┘      JSON reply         └────────┬─────────┘
                                                 │
                                        ┌────────▼─────────┐
                                        │ Vector DB (Chroma)│
                                        │ + embeddings      │
                                        └──────────────────┘
```

## Tech stack

- **Game**: Unity, C#, TextMeshPro, `UnityWebRequest`
- **Backend**: Python, FastAPI, OpenAI API, Chroma
- **Patterns**: RAG-style memory retrieval, dependency injection, service layer

## Demo

1. Start the API locally (`uvicorn` — see bundle docs).
2. Open the Unity scene, send dialogue from the input field.
3. Repeat story beats; retrieve prior references from vector memory.

## Setup (short)

- Backend: copy `.env.example` → `.env`, `pip install -r requirements.txt`, run Uvicorn.
- Unity: assign `NPCChatClient.baseUrl` to your machine.

## Roadmap ideas

- Auth and player accounts
- Emotional state / relationship scores per NPC
- Voice (TTS) and STT pipelines
- Authoring tools for quests and lore ingestion

## License

Specify your license here.
