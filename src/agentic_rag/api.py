from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv

from .models import AskRequest, IngestRequest
from .store import SQLiteCorpus
from .workflow import RAGWorkflow


def create_app() -> FastAPI:
    load_dotenv()
    database = os.getenv("RAG_DATABASE", "./data/rag.sqlite3")
    corpus = SQLiteCorpus(database)
    workflow = RAGWorkflow(corpus)
    app = FastAPI(title="Self-Correcting Agentic RAG", version="0.1.0")
    app.state.corpus = corpus
    app.state.workflow = workflow

    @app.get("/healthz", include_in_schema=False)
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/readyz", include_in_schema=False)
    async def ready() -> dict[str, Any]:
        return {"status": "ready", "indexed_chunks": corpus.count()}

    @app.post("/ask")
    async def ask(body: AskRequest) -> dict[str, Any]:
        try:
            return await workflow.ask(body.question, body.namespace)
        except Exception as exc:
            raise HTTPException(status_code=502, detail=f"RAG workflow failed: {type(exc).__name__}") from exc

    @app.post("/documents")
    async def ingest(body: IngestRequest) -> dict[str, Any]:
        count = corpus.ingest(body.namespace, Path(body.source_path).name, body.content)
        return {"namespace": body.namespace, "source": Path(body.source_path).name, "chunks_indexed": count}

    return app
