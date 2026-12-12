from __future__ import annotations

from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    namespace: str = Field(min_length=1, max_length=100)
    source_path: str = Field(min_length=1, max_length=500)
    content: str = Field(min_length=1, max_length=1_000_000)


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=8000)
    namespace: str = Field(default="demo", min_length=1, max_length=100)


class Citation(BaseModel):
    chunk_id: str
    source_path: str
    heading: str | None = None
    excerpt: str
    relevance: float


class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]
    abstained: bool
    rewrite_count: int
    trace: list[str]
