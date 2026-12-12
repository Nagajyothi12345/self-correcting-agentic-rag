# Document access rules

## Namespace isolation

Documents are indexed into a named namespace such as `engineering`, `support`, or `finance`. Every retrieval request must be authorized for that namespace before search. A namespace label is a filter, not authentication by itself.

## Source tracking

Keep the original source path, revision or checksum, and ingestion time with each document. When a source is replaced, remove its previous chunks before indexing the new revision. Answers should cite the stored source identifier so a reader can open the original document.

## Sensitive content

Do not ingest credentials, private keys, or unnecessary personal data. Restrict the corpus database and backups. Redact content before sending excerpts to an external model unless the data owner has approved the destination.
