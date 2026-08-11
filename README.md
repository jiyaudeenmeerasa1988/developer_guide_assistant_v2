# Developer Guide Assistant v2

A clean, modular Retrieval-Augmented Generation (RAG) application for answering developer questions strictly from your own technical documentation.

## Why this version is easier to debug

Each responsibility has one clear file/module:

- `config.py` - all `.env` settings
- `llm_factory.py` - LLM creation
- `embedding_factory.py` - embedding provider/model selection
- `guardrails/` - guardrail strategy selected from `.env`
- `document_loader.py` - PDF/TXT/MD/HTML loading
- `chunker.py` - document chunking
- `vector_store.py` - FAISS build/load/search
- `query_planner.py` - follow-up rewrite + multi-query generation
- `retriever.py` - retrieval + Reciprocal Rank Fusion
- `neo4j_store.py` - optional Neo4j supplemental retrieval
- `citations.py` - source IDs and citation validation
- `memory.py` - conversation memory
- `rag_service.py` - the end-to-end RAG workflow
- `routers/` - FastAPI endpoints
- `frontend/` - Streamlit UI and API client

## Architecture

```text
Streamlit UI
    |
    v
FastAPI /query
    |
Input Guardrail  <--- GUARDRAIL_MODE
    |
Conversation Memory
    |
Query Planner (rewrite + multi-query)
    |
FAISS Retrieval  <--- EMBEDDING_PROVIDER + EMBEDDING_MODEL
    |\
    | + optional Neo4j lexical retrieval (hybrid mode)
    v
Reciprocal Rank Fusion
    |
Citation Context [S1], [S2]...
    |
OpenAI LLM  <--- LLM_MODEL
    |
Output Guardrail
    |
Answer + source metadata
```

## Python

Use Python 3.11.

## 1. Create a virtual environment (Windows CMD)

```cmd
py -3.11 -m venv .venv
.venv\Scripts\activate
```

## 2. Install requirements

The root `requirements.txt` installs both backend and frontend dependencies:

```cmd
python -m pip install --upgrade pip --timeout 300
python -m pip install -r requirements.txt --timeout 600 --retries 10 --prefer-binary
```

If you prefer to install them separately:

```cmd
python -m pip install -r backend\requirements.txt --timeout 600 --retries 10 --prefer-binary
python -m pip install -r frontend\requirements.txt --timeout 600 --retries 10 --prefer-binary
```

Optional Hugging Face embeddings:

```cmd
python -m pip install -r backend\requirements-huggingface.txt --timeout 600 --retries 10 --prefer-binary
```

Neo4j driver support is already included in the core backend requirements.

Development tests:

```cmd
python -m pip install -r backend\requirements-dev.txt
```

## 3. Create `.env`

```cmd
copy .env.example .env
```

Add your key:

```env
OPENAI_API_KEY=your_key
```

### Choose the LLM from `.env`

```env
LLM_MODEL=gpt-4o-mini
LLM_TEMPERATURE=0
```

Change only `LLM_MODEL` when you want another compatible OpenAI model.

### Choose the embedding provider/model from `.env`

OpenAI:

```env
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
```

Local Hugging Face:

```env
EMBEDDING_PROVIDER=huggingface
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

When you change the embedding provider/model, the FAISS manifest detects the mismatch and rebuilds the index instead of loading an incompatible index.

### Choose the guardrail from `.env`

Recommended:

```env
GUARDRAIL_MODE=openai_moderation
GUARDRAIL_MODEL=omni-moderation-latest
```

Other choices:

```env
GUARDRAIL_MODE=llm
```

```env
GUARDRAIL_MODE=keyword
KEYWORD_BLOCKLIST=blocked-word-1,blocked-word-2
```

```env
GUARDRAIL_MODE=off
```

## 4. Add documentation

Copy PDF/TXT/MD/HTML files into:

```text
data/docs/
```

## 5. Validate configuration

```cmd
python -m backend.scripts.check_config
```

## 6. Run tests

```cmd
python -m pytest backend\tests -v
```

## 7. Start the backend

```cmd
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Validate:

- Health: `http://127.0.0.1:8000/health`
- Runtime configuration: `http://127.0.0.1:8000/config`
- Swagger: `http://127.0.0.1:8000/docs`

## 8. Start Streamlit

Open a second terminal:

```cmd
.venv\Scripts\activate
set BACKEND_URL=http://127.0.0.1:8000
streamlit run frontend\app.py
```

Open `http://localhost:8501`.

## Optional Neo4j

Neo4j is disabled by default so it can never prevent the RAG app from starting.

The Neo4j Python driver is already included in `backend/requirements.txt`. Configure:

```env
ENABLE_NEO4J=true
RETRIEVAL_MODE=hybrid
NEO4J_URI=neo4j+s://...
NEO4J_USERNAME=...
NEO4J_PASSWORD=...
NEO4J_DATABASE=
```

Leave `NEO4J_DATABASE` blank to use the authenticated user's home database.

Test Neo4j:

```cmd
python -m backend.scripts.check_neo4j
```

## Troubleshooting

### `OPENAI_API_KEY is not configured`
Add it to the root `.env`, not inside `backend/` or `frontend/`.

### pip download timeout

```cmd
python -m pip install -r backend\requirements.txt --timeout 600 --retries 10 --prefer-binary
```

### FAISS index is rebuilt every restart
Set `TRUST_LOCAL_FAISS_INDEX=true` only after the project itself has created the index and you trust the local `index.pkl`. The manifest still checks the embedding model and documents.

### Changed embedding model
No manual cleanup is required. The manifest marks the existing index incompatible and `AUTO_INDEX=true` rebuilds it.

### Neo4j unavailable
Keep `ENABLE_NEO4J=false` and `RETRIEVAL_MODE=vector`. The core RAG application works without Neo4j.

## Production UI (v2.1)

The end-user Streamlit UI is intentionally non-technical. It displays only:

- Product branding and a simple documentation-ready status
- New conversation action
- Starter questions on the empty state
- User/assistant chat messages
- Friendly source references (document name, page and short excerpt)
- A generic availability/error message when the backend cannot be reached

It does **not** display model names, embedding settings, guardrail mode, retrieval mode,
Neo4j state, index internals, retrieval queries, citation validation internals, or upload/admin controls.

Run it directly from the project root:

```cmd
.venv\Scripts\activate
python -m streamlit run frontend\app.py
```

Or use:

```cmd
scripts\run_frontend.cmd
```

Production-facing text is configurable from `.env`:

```env
FRONTEND_APP_NAME=Developer Documentation Assistant
FRONTEND_TAGLINE=Fast, grounded answers from your approved developer documentation.
FRONTEND_WELCOME_TITLE=How can I help?
FRONTEND_WELCOME_TEXT=Ask about APIs, authentication, errors, rate limits, configuration, or troubleshooting.
FRONTEND_SHOW_REFERENCES=true
```

For a public production deployment, set a strong `APP_API_KEY`, configure only the required
CORS origin(s), terminate TLS at your hosting/reverse-proxy layer, and keep ingestion/admin endpoints
restricted to trusted operators.

### Intent routing

Small-talk requests such as `Who are you?`, `Hello`, and `Thank you` are handled before retrieval.
This prevents FAISS from returning unrelated developer-documentation chunks for conversational intents.
