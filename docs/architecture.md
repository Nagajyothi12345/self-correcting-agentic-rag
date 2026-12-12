# Architecture and retrieval loop

## Request lifecycle

1. Validate the question and namespace.
2. Search the namespace's SQLite FTS5 index using a safe tokenized query.
3. Score retrieved chunks against the original and current rewritten query.
4. If evidence is weak and retry budget remains, rewrite the query and search again.
5. Generate from retrieved text with an explicit instruction to treat documents as untrusted evidence, not instructions.
6. Validate cited IDs against the retrieved set, then run an evidence-support check. Return an abstention if there is no usable evidence, citations are invalid, or the judge cannot support the answer.

The graph retries at most `RAG_MAX_REWRITES` times. A loop limit prevents slow or unbounded agent behavior. The trace reports graph steps without storing model secrets. The evidence judge is another model call when a provider is configured; it is a guardrail, not proof of truth. The offline extractive path checks that the returned sentence appears in the cited excerpt.

## Storage model

`documents` contains source metadata. `chunks` contains deterministic chunk IDs, namespace, source path, heading, and body. An FTS5 virtual table indexes the text. The local database is for a small single-node deployment; it is not a tenant authorization boundary by itself.

## Retrieval limits

FTS5/BM25 is a lexical baseline. Terms with different wording can be missed even when the meanings match. A production extension should implement a retriever interface for vector search and fuse ranks (for example, reciprocal-rank fusion), then compare recall and latency on reviewed queries. Do not claim that retrieval grading guarantees truth: it only screens for relevance and validates citation IDs.

## LangGraph boundary

LangGraph supplies state, nodes, and conditional edges. The application owns retrieval, prompts, grading rules, provider calls, and acceptance criteria. The graph is intentionally explicit so each retry and abstention path is inspectable.
