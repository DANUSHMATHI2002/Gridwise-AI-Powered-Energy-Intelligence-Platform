# Architecture and operational controls

## Request path
1. User uploads a document and supplies provenance metadata.
2. Parser extracts text and page references; SHA-256 identifies exact file content.
3. Chunker creates overlapping passages with source/page/hash metadata.
4. SQLite FTS5 persists searchable passages and supports ranked lexical retrieval.
5. Research workflow retrieves top-k evidence, builds source tags, runs a bounded tool-calling LLM agent whose only available tool searches the local corpus, then performs structured extraction.
6. UI displays the answer, JSON, source register and full retrieved excerpts.

## Design choices
SQLite FTS5 is a low-friction, inspectable baseline with no embedding download or vector-database service. It is not semantic retrieval. A future adapter can add sentence-transformer embeddings and a vector store, benchmarked against the lexical baseline before switching defaults.

## Production controls still required
Authentication/authorization, encrypted storage, tenant isolation, retention/deletion workflow, malware scanning, upload quotas, API budget limits, structured output validation, tracing, rate limiting, secrets management, CI, container scanning, and human review for consequential decisions.
