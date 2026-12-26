# Build and verification status

## Checks completed in this environment
- Python compilation: both projects pass `compileall`.
- AETHER tests: 2 passed (past-only lag/rolling features; missing-hour preservation).
- AETHER model smoke test: seasonal baseline, HistGradientBoosting and ExtraTrees backtest executed on a synthetic fixture only. This is a code-path test, not an energy-market result.
- GRIDWISE tests: 3 passed (document chunking/metadata, SQLite retrieval/deduplication, no-key agent fallback).
- GRIDWISE offline workflow: indexed a temporary local text fixture and retrieved evidence successfully. No API call or external document was used.

## Not yet verified
- OPSD download and full model training on the actual source dataset: this environment previously failed DNS resolution for the OPSD host.
- Streamlit browser rendering: Streamlit is not installed in this execution environment.
- Chroma/SentenceTransformer semantic mode: optional packages are not installed.
- Live OpenAI tool-calling and structured extraction: requires a user API key and network access.
- Genuine application screenshots and real-data performance metrics.

The code is a production-style portfolio implementation, not a certified production trading system. Do not claim live-data validation, deployment, or model performance until those steps have actually been completed.
