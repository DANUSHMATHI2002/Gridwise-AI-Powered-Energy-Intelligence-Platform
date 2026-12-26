# ATHER — AI Energy Market Intelligence Analyst

An evidence-first research application for European energy reports. It ingests documents, extracts text with provenance, creates overlapping chunks, indexes them in local SQLite FTS5, retrieves supporting passages, runs a bounded tool-calling LLM agent that searches the local corpus, returns cited findings and validates structured JSON extraction.

## Product capabilities
- PDF, TXT, Markdown and CSV ingestion with a 25 MB per-file limit.
- SHA-256 content fingerprints, page numbers and source metadata.
- Local persistent SQLite FTS5 retrieval baseline; optional Chroma + SentenceTransformer semantic retrieval adapter.
- Bounded OpenAI tool-calling research agent; its only tool searches the indexed corpus.
- Structured fact extraction with JSON validation and explicit abstention.
- Citation tags `[S1]` mapped to source, page and metadata.
- Retrieval-only fallback when no API key is configured.
- Explicit abstention policy, prompt-injection boundary and JSON schema checks.
- Downloadable research result and evaluation question runner.

## Run locally
Python 3.10–3.12 recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Copy `.env.example` to `.env`. Add `OPENAI_API_KEY` to enable the tool-calling LLM agent; without it, ingestion and retrieval-only evidence inspection still work. Keep `.env` out of Git. Then run:

```bash
streamlit run app.py
```

Without an API key, document ingestion and retrieval still work; LLM synthesis and structured extraction are deliberately disabled. Uploaded documents are stored in `storage/` and should not be committed unless licensing and confidentiality allow it.

## Architecture
`src/ingest.py` → `src/store.py` or `src/vector_store.py` → `src/agent.py` → `src/llm.py` → `src/workflows.py` → Streamlit UI. SQLite FTS5 provides a transparent lexical baseline. Optional semantic mode is available through Chroma + SentenceTransformer. Install `pip install -r requirements-semantic.txt` and set `RETRIEVAL_BACKEND=chroma` in `.env`. Benchmark both modes on the same labelled query set before selecting a production default.

## Evaluation
Add representative questions and expected source IDs to `evaluation/questions.jsonl`. Run `python evaluate.py`. Manually label retrieval relevance, citation precision/recall, answer faithfulness, abstention correctness and structured extraction validity. The runner does not invent aggregate scores.

## Security and limitations
- Documents are untrusted input; the system instructs the model to ignore embedded commands, but prompt-injection risk is not eliminated.
- Only text-based PDFs are supported; scanned documents need OCR.
- LLM answers can be wrong; verify cited passages before using outputs.
- Source URL and region/technology metadata are user-supplied and should be verified.
- Local storage is not a multi-user production deployment. Add authentication, encryption, retention controls, malware scanning, audit logs, access control, observability and a managed database before exposing it to a team.
- Not a trading recommendation, market execution tool or profit predictor.
