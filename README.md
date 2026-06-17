# AI portfolio bundle

This folder contains four related projects you can grow into a standout portfolio:

| Project | Role |
|--------|------|
| `npc-game-backend` | FastAPI service: LLM NPC chat, NumPy vector memory, per-NPC history |
| `unity-npc-client` | Unity C# client posting to `/npc/chat` with TMP UI |
| `rag-saas` | FastAPI + React: PDF upload, chunking, embeddings, RAG chat per user (NumPy index) |
| `ai-agent-system` | LangChain tool-calling agent (search, calculator, file read) |

## Documentation (start here)

- [Master overview & concepts](docs/00-OVERVIEW-AND-CONCEPTS.md)
- [NPC backend: architecture, E2E, deployment](docs/01-NPC-BACKEND.md)
- [Unity integration](docs/02-UNITY-CLIENT.md)
- [RAG SaaS full stack](docs/03-RAG-SAAS.md)
- [Agent system](docs/04-AI-AGENT-SYSTEM.md)
- [Deployment & production checklist (all projects)](docs/05-DEPLOYMENT.md)
- [Windows / Python troubleshooting](docs/06-TROUBLESHOOTING-WINDOWS.md)

## Quick start order

1. Configure `.env` from each `.env.example` (OpenAI key required).
2. Run NPC backend: see `docs/01-NPC-BACKEND.md`.
3. Point Unity `NPCChatClient` `baseUrl` at that server.
4. Run RAG backend on **port 8001** and `npm install && npm run dev` in `rag-saas/frontend` (Vite proxies API calls).
5. Run the agent: `python main.py` from `ai-agent-system` with `.env` set.

## Environment tip

On Windows, **Python 3.11+** is fine; vector storage uses **NumPy** (no Chroma / MSVC required). See `docs/06-TROUBLESHOOTING-WINDOWS.md` for older notes.

## One-shot dev start (Windows)

From `C:\Users\intru\ai-portfolio-projects`:

```powershell
.\scripts\start-all.ps1 -KillExisting
```

This starts NPC + RAG backends and the Vite UI, waits for `/health`, logs under `scripts/logs/` with **second-accurate timestamps**, and opens **Chrome** to the Swagger pages and the React app. See [scripts/README.md](scripts/README.md) for options and individual scripts.
