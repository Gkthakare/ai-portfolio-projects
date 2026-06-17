# Project 1 — NPC game backend (FastAPI + OpenAI + Chroma)

## What it does

- Accepts `POST /npc/chat` with `npc_id` and `message`.
- Loads an **NPC profile** (name, traits, backstory) and **world context** from settings.
- Retrieves **top similar memories** for that NPC from an on-disk **NumPy** index (cosine similarity; scoped by `npc_id`).
- Builds prompt layers:
  - **System**: personality + world + retrieved memories + style rules.
  - **History**: recent turns per NPC (in-memory `defaultdict`).
  - **User**: current player message.
- Calls the chat model via `LLMService` (swappable model id from `.env`).
- Optionally **writes** a new memory embedding summarizing the exchange (`store_memory`, default true).

Additional: `POST /npc/memory` to manually insert a memory string.

## Folder structure

```
npc-game-backend/
  app/
    main.py              # FastAPI app, logging, router mount
    config.py            # pydantic-settings from .env
    dependencies.py      # DI: OpenAI client, Chroma store, services
    models/
      schemas.py         # Request/response DTOs
      npc_profile.py     # Static NPC definitions + default fallback
    memory/
      vector_store.py    # NumPy + OpenAI embeddings (persisted)
    services/
      llm_service.py     # Thin chat wrapper
      npc_service.py     # Prompting + history + memory read/write
    routes/
      health.py
      npc.py
    routes/__init__.py   # Aggregates routers
  requirements.txt
  .env.example
```

## Configuration

Copy `.env.example` to `.env` and set at least:

- `OPENAI_API_KEY`
- Optional: `OPENAI_CHAT_MODEL`, `OPENAI_EMBEDDING_MODEL`, `CHROMA_PERSIST_DIR`, `WORLD_CONTEXT`

## Run locally

```bash
cd npc-game-backend
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open `http://127.0.0.1:8000/docs` for Swagger.

## End-to-end example (curl)

Health:

```bash
curl -s http://127.0.0.1:8000/health
```

Chat (stores memory by default):

```bash
curl -s -X POST http://127.0.0.1:8000/npc/chat ^
  -H "Content-Type: application/json" ^
  -d "{\"npc_id\":\"guard_1\",\"message\":\"Who are you?\"}"
```

Manual memory:

```bash
curl -s -X POST http://127.0.0.1:8000/npc/memory ^
  -H "Content-Type: application/json" ^
  -d "{\"npc_id\":\"guard_1\",\"text\":\"Player showed papers from the merchant guild.\"}"
```

## Design notes

- **Modular LLM**: change model string only in settings; `LLMService` stays stable.
- **Per-NPC history** is process-local RAM; for production you’d persist dialogue (Redis/Postgres) and trim context.
- **Memory growth**: The index grows as JSONL + `.npy`; you may prune, summarize, or age out old memories in a real game.

## Concepts demonstrated

- FastAPI dependency injection
- Layered prompting (system / memory / user)
- Vector RAG scoped by metadata
- Separation of routes vs services vs persistence

## Deployment pointers

See [05-DEPLOYMENT.md](05-DEPLOYMENT.md). Typical pattern: Docker + `uvicorn` behind nginx or a managed container service; persist `CHROMA_PERSIST_DIR` (vector files live there) on a volume.
