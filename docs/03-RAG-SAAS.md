# Project 3 — RAG SaaS (FastAPI + React + Chroma)

## What it does

- **Upload PDF** per logical user: extracts text with `pypdf`, chunks, embeds, stores in a **NumPy** index on disk with `{ user_id, doc_id }` per row.
- **Chat** per user: retrieves top chunks for that `user_id` only, builds a grounded prompt, returns an answer and `chunks_used`.

This demonstrates **multi-tenant document isolation** via filtering at query time (not separate DBs per user).

## Backend layout

```
rag-saas/backend/
  app/
    main.py            # CORS for dev, mounts routes
    config.py
    dependencies.py
    memory/store.py    # chunk_text + NumPy ingest/query
    services/
      ingestion.py     # PDF bytes → text → store
      rag_chat.py      # retrieve → LLM answer
    routes/
      documents.py     # POST /users/{user_id}/upload
      chat.py          # POST /users/{user_id}/chat
    models/schemas.py
```

## Frontend layout

Vite + React (`rag-saas/frontend`):

- Generates/stores a **random `user_id` in `localStorage`** so each browser profile has its own document space.
- Uploads PDF via `multipart/form-data`.
- Chat via JSON POST; Vite **proxy** forwards `/users` and `/health` to the backend.

## Ports (important)

The Vite config proxies to **`http://127.0.0.1:8001`**. Run the backend on 8001 so the dev server works out of the box:

```bash
cd rag-saas/backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

Frontend:

```bash
cd rag-saas/frontend
npm install
npm run dev
```

Open the printed local URL (default `http://127.0.0.1:5173`).

## End-to-end example

1. Start backend (8001) and frontend (`npm run dev`).
2. Upload a small PDF from the UI.
3. Ask a question that appears in the PDF; the answer should cite behaviorally from context (model permitting).
4. Open devtools → Network: observe `POST /users/<id>/upload` and `/chat`.

### curl (upload)

```bash
curl -s -X POST http://127.0.0.1:8001/users/demo-user/upload ^
  -F "file=@C:\path\\to\sample.pdf"
```

### curl (chat)

```bash
curl -s -X POST http://127.0.0.1:8001/users/demo-user/chat ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"What is this document about?\",\"top_k\":6}"
```

## Chunking strategy

`chunk_text` uses a sliding window: `max_chars` with `overlap` to avoid cutting sentences mid-thought. Tune for your PDF types (legal vs slides vs OCR).

## Concepts demonstrated

- Ingestion pipeline (parse → chunk → embed → index)
- Metadata-scoped retrieval (multi-user)
- Simple React UX over a RAG API
- CORS vs dev proxy patterns

## Production extensions

- Real auth (map `user_id` to JWT subject)
- Background jobs for large PDFs
- Object storage for originals; DB for job status
- Hybrid retrieval (BM25 + vectors)

See [05-DEPLOYMENT.md](05-DEPLOYMENT.md).
