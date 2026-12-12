from __future__ import annotations

import argparse
import os
from pathlib import Path

import uvicorn
from dotenv import load_dotenv

from .store import SQLiteCorpus


def ingest() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Index Markdown and text files into the RAG corpus")
    parser.add_argument("directory", type=Path)
    parser.add_argument("--namespace", default="demo")
    args = parser.parse_args()
    corpus = SQLiteCorpus(os.getenv("RAG_DATABASE", "./data/rag.sqlite3"))
    count = 0
    for path in sorted(args.directory.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".md", ".txt"}:
            count += corpus.ingest(args.namespace, path.relative_to(args.directory).as_posix(), path.read_text(errors="replace"))
    print(f"Indexed {count} chunks from {args.directory} in namespace '{args.namespace}'.")


def serve() -> None:
    uvicorn.run("agentic_rag.api:create_app", factory=True, host=os.getenv("RAG_HOST", "127.0.0.1"), port=int(os.getenv("RAG_PORT", "8090")))
