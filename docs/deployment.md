# Deployment notes

- Start with a read-only document corpus, non-sensitive sample data, and an authenticated reverse proxy.
- Keep source namespaces isolated and enforce document authorization before retrieval, not only in the final prompt.
- Use a managed model endpoint or a private OpenAI-compatible service. The extractive local fallback is a demonstration mode, not a substitute for answer evaluation.
- Back up the SQLite database consistently. For concurrent writers or multi-instance serving, move metadata and retrieval to a managed database/vector store.
- Record request IDs, graph step counts, retrieval latency, and abstention rates. Avoid logging source passages, user questions, or answers unless policy allows it.
- Evaluate retrieval recall, citation correctness, groundedness, abstention quality, and latency separately. A successful HTTP response is not evidence of answer quality.
