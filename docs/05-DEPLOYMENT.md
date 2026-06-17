# Deployment and operations (all projects)

This is a practical checklist for moving from “works on my machine” to a demo recruiters can hit.

## Shared prerequisites

- **Secrets**: OpenAI key from environment, not git. Use your host’s secret manager in production.
- **Python**: Prefer **3.11 or 3.12** for broad wheels (embedding + vector DB stacks). See [06-TROUBLESHOOTING-WINDOWS.md](06-TROUBLESHOOTING-WINDOWS.md) if installs fail.
- **Observability**: structured logs (already basic), add request IDs in middleware for FastAPI services.

## NPC backend (`npc-game-backend`)

**Container sketch**

- Base image: `python:3.12-slim`
- `pip install -r requirements.txt`
- `CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]`
- Volume mount for `CHROMA_PERSIST_DIR` so memories survive restarts

**TLS termination**: nginx, Caddy, or cloud load balancer.

**Scale-out caveat**: in-memory conversation history won’t be shared across replicas; move history to Redis/Postgres if you horizontally scale.

## RAG SaaS (`rag-saas/backend` + `frontend`)

**Backend**: same container pattern as above; persist Chroma directory on a disk volume.

**Frontend**: `npm run build` → static assets on:

- Vercel/Netlify/GitHub Pages (set API base URL to public backend), or
- nginx serving `dist/` with API reverse proxy

**CORS**: tighten from `allow_origins=["*"]` to your real UI origin.

**Large files**: add max upload size, virus scanning policy, and async ingestion for big PDFs.

## Agent system (`ai-agent-system`)

Typically **not** exposed raw to the internet. Package as:

- Internal CLI / admin task runner, or
- FastAPI wrapper with auth that accepts a goal and returns a plan

Rate-limit heavily; web search + LLM loops can be expensive.

## Database and storage choices at scale

Chroma is fine for demos and moderate load. For production, teams often use managed vector search (Pinecone, Weaviate Cloud, pgvector on Postgres) and store document metadata relationally.

## Cost controls

- Cap `max_tokens`, message size, and tool iterations.
- Cache embeddings for unchanged chunks.
- Use smaller chat models for drafts; escalate only when needed.

## Minimal “demo deploy” path

1. Dockerize NPC + RAG backends.
2. Push images to GHCR/ECR.
3. Run on a small VM (1–2 vCPU) with `.env` injected.
4. Put Cloudflare (or similar) in front for TLS + basic DDoS protection.
