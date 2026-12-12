# Self-Correcting Agentic RAG

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.0%2B-1C3C3C.svg)](https://docs.langchain.com/oss/python/langgraph/overview)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-green.svg)](LICENSE)

A bounded, citation-verified **LangGraph** question-answering service for organizational documents. It retrieves passages from a namespace-scoped SQLite FTS5 corpus, grades evidence relevance, rewrites weak queries a bounded number of times, generates answers with explicit chunk citations, and **abstains** whenever evidence or verification fails.

---

## Architecture & Corrective Workflow

```mermaid
flowchart LR
    A[User Question] --> B[retrieve: SQLite FTS5 BM25]
    B --> C[grade: Lexical Relevance Filter]
    C -->|Weak evidence & retries remain| D[rewrite: Query Expansion / LLM Rewrite]
    D --> B
    C -->|No evidence after retry limit| F[Abstain]
    C -->|Relevant evidence found| E[answer: Grounded Draft + Chunk IDs]
    E --> G[verify: Citation & Support Judge]
    G -->|Supported| H[Grounded Answer + Citations + Trace]
    G -->|Unsupported or Invalid| F
```

---

## Key Features

| Feature | Details |
| :--- | :--- |
| **Explicit LangGraph State Machine** | Separate `retrieve`, `grade`, `rewrite`, `answer`, and `verify` nodes make every decision observable and bounded (`RAG_MAX_REWRITES`, capped at `4`). |
| **Namespace-Scoped SQLite FTS5** | Local BM25 retrieval with heading-aware Markdown chunking (`max_chars=1100`, `overlap=140`) and atomic source replacement on re-ingestion (no stale chunks). |
| **Dual Generation Modes** | Works out of the box in offline **`extractive-demo`** mode, or connects to any OpenAI-compatible chat endpoint (`RAG_BASE_URL` + `RAG_MODEL`). |
| **Two-Layer Verification & Abstention** | Validates exact `[chunk_id]` citations and runs an independent evidence-support check (LLM JSON judge in model mode; substring verification in extractive mode). Fails closed by abstaining instead of hallucinating. |
| **Execution Trace** | Every `/ask` response returns `answer`, `citations`, `abstained`, `rewrite_count`, `model_mode`, and a compact `trace` list. |

---

## API Endpoints

| Method | Path | Description |
| :---: | :--- | :--- |
| `POST` | `/ask` | Run the self-correcting RAG workflow for a `question` in a `namespace`. |
| `POST` | `/documents` | Ingest or replace a Markdown/text document inside a namespace. |
| `GET` | `/healthz` | Liveness check (`{"status": "ok"}`). |
| `GET` | `/readyz` | Readiness check returning total `indexed_chunks`. |

---

## Quick Start

### Prerequisites
- Python **3.11+** and [`uv`](https://docs.astral.sh/uv/)

### Run Locally (No API Key Required for Extractive Demo)

```bash
uv sync
cp .env.example .env

# 1. Index the included sample runbooks
uv run rag-ingest ./src/agentic_rag/data/knowledge --namespace demo

# 2. Start the API server (default: http://127.0.0.1:8090)
uv run rag-api
```

### Ask a Question

```bash
curl -s http://localhost:8090/ask \
  -H 'content-type: application/json' \
  -d '{
    "question": "How should an on-call engineer respond to an API outage?",
    "namespace": "demo"
  }'
```

### Enable an OpenAI-Compatible LLM

Set `RAG_BASE_URL`, `RAG_MODEL`, and optionally `RAG_API_KEY` in `.env`.

### Run with Docker

```bash
docker build -t self-correcting-agentic-rag .
docker run -p 8090:8090 -v rag_data:/data --env-file .env self-correcting-agentic-rag
```

---

## Project Structure

```text
self-correcting-agentic-rag/
├── docs/
│   ├── architecture.md               # Retrieval, grading, and verification architecture
│   └── deployment.md                 # Deployment and scaling guidance
├── src/agentic_rag/
│   ├── api.py                        # FastAPI endpoints (`/ask`, `/documents`, probes)
│   ├── cli.py                        # CLI commands (`rag-api`, `rag-ingest`)
│   ├── models.py                     # Pydantic schemas (`AskRequest`, `IngestRequest`)
│   ├── provider.py                   # Optional OpenAI-compatible chat completion client
│   ├── store.py                      # Markdown chunker & SQLite FTS5 corpus
│   ├── workflow.py                   # LangGraph self-correcting RAG state machine
│   └── data/knowledge/               # Synthetic example runbooks for local demo
├── Dockerfile                        # Non-root Python 3.12 container with healthcheck
├── pyproject.toml                    # Dependencies and CLI script definitions
└── .env.example                      # Environment variable template
```

---

## Documentation & Design Reference

- [Architecture & Retrieval Notes](docs/architecture.md)
- [Deployment Notes](docs/deployment.md)

The graph structure follows the explicit state and conditional-edge patterns documented in [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) and its [adaptive/corrective RAG examples](https://langchain-ai.github.io/langgraph/tutorials/customer-support/customer-support/). This is an independent reference implementation.

---

## Production Boundaries

SQLite FTS5 provides lexical BM25 search suitable for small single-process deployments—not semantic vector search. For production corpora, add a vector or hybrid retriever, enforce document-level authorization filters, add API authentication, and benchmark retrieval recall and faithfulness on a domain evaluation set.

---

## License

Apache-2.0. See [LICENSE](LICENSE).
