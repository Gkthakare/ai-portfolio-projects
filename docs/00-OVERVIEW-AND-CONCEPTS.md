# Overview and shared concepts

This bundle implements three common AI product patterns: **conversational NPCs with memory**, **document-grounded Q&A (RAG)**, and **tool-using agents**. The same ideas appear across enterprise products (support bots, internal knowledge search, workflow automation).

## Core ideas

### Large language models (LLMs)

An LLM predicts the next tokens given prior text. For applications you call an API (here: OpenAI) with **messages**: a `system` instruction, optional prior dialogue, and the latest `user` turn. Temperature controls randomness (higher = more creative, lower = more deterministic).

### Embeddings and vector search

**Embeddings** map text into a numeric vector so that “similar meaning” is often “close in vector space.” Steps:

1. Split documents or dialogue into chunks (for RAG) or store salient lines (for NPC memory).
2. Call an embedding model (e.g. `text-embedding-3-small`).
3. Store vectors in a **vector database** (here: Chroma persistent store) with **metadata** (NPC id, user id, document id).
4. At query time, embed the question (or player line), retrieve nearest neighbors, inject them into the prompt.

This is **semantic search**: it complements keyword search and works well for paraphrases.

### Retrieval-augmented generation (RAG)

**Generation** alone can hallucinate. **RAG** retrieves relevant excerpts first, then asks the model to answer **using only (or primarily) those excerpts**. Trade-offs:

- Pros: Grounding, citations possible, updates by re-ingesting docs.
- Cons: Retrieval mistakes become answer mistakes; chunking and metadata matter.

### Agents and tools

An **agent** loops: plan → call a **tool** (search, calculator, file read) → observe result → continue until it can answer. Framework: LangChain `AgentExecutor` with **tool calling** (the model emits structured tool requests). This is how you combine LLM reasoning with real-time data and safe arithmetic.

### Clean architecture (what the code is doing)

- **Routes**: HTTP shapes only; no business logic.
- **Services**: orchestration (build prompt, call LLM, update history).
- **Memory / store**: vector persistence; no HTTP knowledge.
- **Dependencies**: FastAPI `Depends()` wires settings, clients, and services (testable, swappable).

## How the four pieces fit a “game + portfolio” story

- **NPC backend + Unity**: realtime character dialogue with long-term recall.
- **RAG SaaS**: same tech as “chat with PDFs” products; shows ingestion and multi-tenant scoping.
- **Agent**: shows automation and planning beyond single-turn chat.

## Security and production (high level)

- Never commit API keys; use `.env` or a secret manager.
- For public deployments, add auth (JWT, API keys), rate limits, and input size limits.
- Sandbox file and tool access (the agent workspace uses a path confinement check).
- Log prompts and tool steps carefully; avoid logging secrets or PII.

See [05-DEPLOYMENT.md](05-DEPLOYMENT.md) for a practical checklist.
