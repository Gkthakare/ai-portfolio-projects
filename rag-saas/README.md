# RAG SaaS (backend + frontend)

See [../docs/03-RAG-SAAS.md](../docs/03-RAG-SAAS.md).

**Backend (port 8001 — matches Vite proxy)**

```bash
cd backend
cp .env.example .env
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

**Frontend**

```bash
cd frontend
npm install
npm run dev
```
