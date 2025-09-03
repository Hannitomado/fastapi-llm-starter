# fastapi-llm-starter

A minimal, production-minded **FastAPI LLM service** that supports **chat** and **RAG** (retrieval-augmented generation), runs with either **OpenAI** or **open-source models via Ollama**, includes **request-ID logging**, **API-key protection on ingest**, **tests + lint + types**, and **CI**.

---

## Table of contents

- [Why this project](#why-this-project)
- [Features](#features)
- [Architecture](#architecture)
- [Tech choices](#tech-choices)
- [Quickstart](#quickstart)
- [Provider modes (OpenAI vs Ollama)](#provider-modes-openai-vs-ollama)
- [Environment](#environment)
- [API](#api)
- [RAG flow](#rag-flow)
- [Logging & observability](#logging--observability)
- [Quality gates (tests, lint, types, CI)](#quality-gates-tests-lint-types-ci)
- [Project structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Roadmap (v2)](#roadmap-v2)
- [License](#license)

---

## Why this project

Modern LLM applications benefit from clear APIs, configuration separation, provider portability, basic security, observability, and tests. This starter demonstrates those fundamentals with minimal dependencies and a codebase small enough to audit in one sitting.

---

## Features

- **Endpoints**
  - `GET /health` – liveness plus **LLM readiness** (`up/down`, cached)
  - `POST /v1/chat` – general chat (system + user messages)
  - `POST /v1/rag/ingest` – **protected** (API key) text ingestion
  - `POST /v1/rag/query` – RAG answer with **citations**

- **LLM provider abstraction**
  - **OpenAI** (cloud) or **Ollama** (local open-source models such as Llama 3.1)
  - Switch via `.env` only; no code changes

- **RAG**
  - **Chroma** persistent vector store (`data/chroma`)
  - **SentenceTransformers** embeddings (`all-MiniLM-L6-v2`)
  - Simple pipeline (retrieve → prompt → generate → cite), easy to extend

- **Operational hygiene**
  - **Request IDs** in logs and responses (`X-Request-ID`)
  - **API key** security on write endpoints
  - **Tests** (pytest), **lint** (Ruff), **types** (mypy), **pre-commit**, **CI** (GitHub Actions)

---

## Architecture

```
Client
  │
  ├── GET /health         ──► Health router ──► LLM readiness (cached ping)
  │
  ├── POST /v1/chat       ──► Chat router ───► LLM client (OpenAI or Ollama)
  │
  ├── POST /v1/rag/ingest ──► RAG router ───► (API key) ─► Split ─► Embed ─► Chroma
  │
  └── POST /v1/rag/query  ──► RAG router ───► Retrieve ─► Build context ─► LLM ─► Citations
```

Key boundaries:

- `app/llm/client.py` — provider logic (OpenAI/Ollama)  
- `app/rag/*` — splitting, embedding, vector store, retrieval, and pipeline  
- `app/core/*` — configuration, middleware (request IDs), dependencies (API key)  
- `app/api/v1/*` — API routes  

---

## Tech choices

- **FastAPI + Uvicorn** — modern async Python API  
- **LiteLLM** — provider abstraction (OpenAI/Ollama; can add more later)  
- **SentenceTransformers** — local embedding generation  
- **Chroma** — embedded vector store for local development  
- **pytest, Ruff, mypy, pre-commit** — quality gates  
- **GitHub Actions** — CI on push/PR  

---

## Quickstart

> Windows users: examples use Git Bash/PowerShell friendly commands.

### 1) Clone & virtual environment
```bash
git clone https://github.com/<you>/fastapi-llm-starter.git
cd fastapi-llm-starter
python -m venv .venv
source .venv/Scripts/activate   # PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2) Configure `.env`
Select **one** provider (see next section). Minimal example for **Ollama**:

```env
ENV=dev
LLM_PROVIDER=ollama
LLM_MODEL=llama3.1
LLM_BASE_URL=http://localhost:11434

DB_URL=sqlite:///./local.db
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
LOG_LEVEL=INFO
VECTORSTORE_DIR=data/chroma

API_KEY=mysecret123
```

> Keep your real `.env` uncommitted. Include a `.env.example` with placeholders.

### 3) (If using Ollama) pull a local model
```bash
ollama pull llama3.1
curl http://localhost:11434/api/tags   # should list llama3.1
```

### 4) Run the API
```bash
uvicorn app.main:app --reload --port 8001
# Swagger UI: http://localhost:8001/docs
```

### 5) Sanity checks
```bash
# Health (should include "llm":"up")
curl http://localhost:8001/health

# Chat
curl -s -X POST http://localhost:8001/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"system":"Be concise.","messages":[{"role":"user","content":"Say hi"}]}'
```

### 6) RAG demo
```bash
# Ingest (requires API key)
curl -s -X POST http://localhost:8001/v1/rag/ingest \
  -H "Content-Type: application/json" \
  -H "X-API-Key: mysecret123" \
  -d '{"source":"readme","text":"FastAPI LLM Starter provides chat and RAG endpoints."}'

# Query
curl -s -X POST http://localhost:8001/v1/rag/query \
  -H "Content-Type: application/json" \
  -d '{"query":"What is this project about?","top_k":3}'
```

### 7) Optional: Docker
The provided `Dockerfile` runs the API on **port 8080** in the container. You can map it locally:
```bash
docker build -t fastapi-llm-starter .
docker run -p 8080:8080 --env-file .env fastapi-llm-starter
# Now call http://localhost:8080/health
```

---

## Provider modes (OpenAI vs Ollama)

Switch providers via `.env` without code changes.

**OpenAI (cloud)**
```env
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=sk-...
# optional: LLM_BASE_URL for OpenAI-compatible proxies
```

**Ollama (local, open-source)**
```env
LLM_PROVIDER=ollama
LLM_MODEL=llama3.1
LLM_BASE_URL=http://localhost:11434
# No API key required
```

---

## Environment

| Key | Purpose | Example |
|---|---|---|
| `LLM_PROVIDER` | `openai` or `ollama` | `ollama` |
| `LLM_MODEL` | model name for provider | `llama3.1` |
| `OPENAI_API_KEY` | required only for OpenAI mode | `sk-...` |
| `LLM_BASE_URL` | base URL for provider (Ollama or OpenAI-compatible) | `http://localhost:11434` |
| `EMBEDDING_MODEL` | SentenceTransformers model | `sentence-transformers/all-MiniLM-L6-v2` |
| `VECTORSTORE_DIR` | Chroma data directory | `data/chroma` |
| `API_KEY` | required header for ingest | `mysecret123` |

---

## API

### `GET /health`

- **200**:
  ```json
  { "status": "ok", "llm": "up" }
  ```

### `POST /v1/chat`

**Request**
```json
{
  "system": "You are helpful.",
  "messages": [
    { "role": "user", "content": "Say hi" }
  ]
}
```

**Response**
```json
{ "reply": "Hi!" }
```

### `POST /v1/rag/ingest`  (protected)

**Headers**: `X-API-Key: <your key>`

**Request**
```json
{
  "source": "readme",
  "text": "FastAPI LLM Starter provides chat and RAG endpoints."
}
```

**Response**
```json
{ "status": "ok", "chunks_added": 1, "source": "readme" }
```

### `POST /v1/rag/query`

**Request**
```json
{ "query": "What is this project about?", "top_k": 3 }
```

**Response**
```json
{
  "answer": "FastAPI LLM Starter provides chat and RAG endpoints.",
  "citations": ["readme"]
}
```

---

## RAG flow

1. **Ingest**: split text into chunks (paragraph + char window with overlap), embed with SentenceTransformers, store in **Chroma** with metadata (`source`, `chunk_id`).  
2. **Query**: embed the query, retrieve top-k chunks, build a context prompt, call the LLM with a constrained system prompt (“answer only from context”), return **answer + unique source citations**.  

Main files:  
- `app/rag/splitter.py` — chunking  
- `app/rag/embeddings.py` — embedding model loader  
- `app/rag/vectorstore.py` — Chroma adapter  
- `app/rag/retriever.py` — top-k retrieval  
- `app/rag/pipeline.py` — context building + LLM call + citations  

---

## Logging & observability

- **Request IDs**  
  Middleware injects a UUID into a context variable per request, returned in headers (`X-Request-ID`) and attached to every log line.

- **Structured JSON logs**  
  Example:
  ```json
  {"level":"INFO","name":"app.api.v1.routes_health","request_id":"...","message":"Health check called"}
  ```

- **LLM readiness cache**  
  `GET /health` uses a cached `llm_ready()` (TTL ~60s) to avoid pinging the model on every health probe.

---

## Quality gates (tests, lint, types, CI)

- **Run locally**
  ```bash
  ruff check .
  mypy app
  pytest -q
  ```

- **Pre-commit**
  ```bash
  pre-commit install
  # Automatically runs Ruff + mypy on commit
  ```

- **CI**
  - `.github/workflows/ci.yml` runs Ruff, mypy, and pytest on push/PR.

---

## Project structure

```
fastapi-llm-starter/
  app/
    api/
      v1/
        routes_chat.py
        routes_health.py
        routes_rag.py
    core/
      config.py
      dependencies.py      # API key enforcement
      logger.py
      middleware.py        # RequestIdMiddleware
      request_id.py
    llm/
      client.py            # provider-aware (OpenAI or Ollama)
    rag/
      embeddings.py
      ingest.py
      pipeline.py
      retriever.py
      splitter.py
      vectorstore.py
  tests/
    test_health.py
    test_rag_ingest.py
    test_rag_query.py
  .github/workflows/ci.yml
  requirements.txt
  Dockerfile
  mypy.ini
  .pre-commit-config.yaml
  .env.example
```

---

## Troubleshooting

- **`{"llm":"down"}` in `/health`**
  - Ollama not running or model not pulled (`ollama pull llama3.1`).
  - OpenAI mode without `OPENAI_API_KEY`.

- **Ingest returns 401**
  - Missing/wrong header: `X-API-Key: <your key>`.
  - Ensure `API_KEY` in `.env` matches the header value.

- **Slow first response**
  - SentenceTransformer model load and LLM warm-up on first call.

- **“RAG not implemented yet.”**
  - Ensure only one `/query` endpoint exists and that it calls `rag_answer()`.

---

## Roadmap (v2)

- File ingestion: accept `.txt`/`.pdf` upload and extract text  
- Reranker: add a reranking stage (e.g., BGE, Cohere ReRank)  
- Authentication on read endpoints; optional JWT/OAuth  
- Observability: latency, request/response size, cost tracking (OpenAI)  
- Deployment guides: Render/Fly.io; container health probes  
- Evaluation: basic retrieval metrics (precision@k); regression tests  
- Documentation: architecture diagram and schema tables  

---

## License

MIT
