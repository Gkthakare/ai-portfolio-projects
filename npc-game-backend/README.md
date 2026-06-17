# NPC game backend

FastAPI service for LLM NPC dialogue with Chroma memory. Full documentation: [../docs/01-NPC-BACKEND.md](../docs/01-NPC-BACKEND.md).

**Run**

```bash
cp .env.example .env
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Example**

```bash
curl -s -X POST http://127.0.0.1:8000/npc/chat -H "Content-Type: application/json" -d "{\"npc_id\":\"guard_1\",\"message\":\"Hello\"}"
```
