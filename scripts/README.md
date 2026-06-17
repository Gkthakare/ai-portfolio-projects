# Dev scripts (Windows PowerShell)

All scripts write **timestamped logs** (`yyyy-MM-dd HH:mm:ss`) under `scripts/logs/`. Uvicorn/Vite **stdout/stderr** append to per-service log files; orchestration messages go to the **session** log.

## Prerequisites

- Python on PATH (`py` launcher preferred) — set `PORTFOLIO_PYTHON` to override, e.g. `py -3.12`
- Node.js + npm for the RAG frontend (or use `start-all.ps1 -SkipFrontend`)
- `.env` files copied from `.env.example` in `npc-game-backend` and `rag-saas/backend` (OpenAI key)

## Main commands

From repo root `C:\Users\intru\ai-portfolio-projects`:

```powershell
# Stop dev servers on ports 8000, 8001, 5173
.\scripts\stop-all.ps1

# Start everything: backends + frontend, health-wait, open Chrome tabs (Swagger + UI)
.\scripts\start-all.ps1 -KillExisting

# Health only (after servers are up)
.\scripts\test-health.ps1
```

### Flags (`start-all.ps1`)

| Flag | Meaning |
|------|--------|
| `-KillExisting` | Free ports 8000 / 8001 / 5173 before starting |
| `-NoChrome` | Do not open Google Chrome |
| `-SkipFrontend` | Skip `npm run dev` (port 5173) |

### Individual starters

```powershell
.\scripts\start-npc-backend.ps1
.\scripts\start-rag-backend.ps1
.\scripts\start-rag-frontend.ps1
```

## Logs

| File pattern | Contents |
|--------------|----------|
| `session-*.log` | `start-all` orchestration, health results, errors |
| `npc-backend-*.log` | Uvicorn stdout/stderr for NPC API |
| `rag-backend-*.log` | Uvicorn for RAG API |
| `rag-frontend-*.log` | Vite / npm |
| `stop-*.log` | Port cleanup |
| `test-health-*.log` | Probe results |

Chrome opens:

- `http://127.0.0.1:8000/docs` — NPC API
- `http://127.0.0.1:8001/docs` — RAG API  
- `http://127.0.0.1:5173/` — RAG React UI (unless `-SkipFrontend`)

## Troubleshooting

- If a port is still busy, run `.\scripts\stop-all.ps1` again or reboot stray `python`/`node` processes.
- If Python deps fail (Chroma build), use Python **3.11–3.12** — see `docs/06-TROUBLESHOOTING-WINDOWS.md`.
- **`test-health` fails on port 5173** but Vite says it started: the dev server must be running (`start-all` or `npm run dev`). The Vite config binds **`127.0.0.1:5173`** so it matches `http://127.0.0.1` probes; restart the frontend after pulling changes.
