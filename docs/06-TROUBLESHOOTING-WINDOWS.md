# Windows troubleshooting (Python, Chroma, builds)

## Vector storage (updated)

The NPC and RAG backends use **NumPy + JSONL on disk** for embeddings (same `CHROMA_PERSIST_DIR` / folder in `.env` — name kept for compatibility). **Chroma is no longer required**, so you should not see `chroma-hnswlib` build errors after `git pull` / updated `requirements.txt`.

## Symptom: legacy Chroma / `chroma-hnswlib` fails to build

Older revisions used Chroma, which depends on native code. On Windows you may see:

- “Microsoft Visual C++ 14.0 or greater is required”
- or linker errors when building `pydantic-core` on very new Python versions

## Recommended fix (fastest)

1. Install **Python 3.12.x** 64-bit from python.org.
2. Create a fresh venv:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\activate
pip install -U pip
pip install -r requirements.txt
```

## Alternative: install Build Tools

Install [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) with MSVC workload, then retry `pip install` on your current Python.

## Python 3.14 / pre-release Pythons

Many scientific/native wheels lag newest CPython versions. For portfolio work, **stay on 3.11–3.12** unless you maintain your own build chain.

## Corporate proxies

If `pip` times out, configure `PIP_INDEX_URL` or use an internal mirror.

## Unity HTTP on Windows

For local testing, `http://127.0.0.1:8000` is fine. Firewall prompts may appear the first time Python listens on `0.0.0.0`.
