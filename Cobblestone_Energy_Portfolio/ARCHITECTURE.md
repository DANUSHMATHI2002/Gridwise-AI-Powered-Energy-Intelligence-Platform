# Portfolio architecture

```mermaid
flowchart LR
  subgraph AETHER[ AETHER - Forecasting ]
    A1[OPSD hourly data] --> A2[Validation and cleaning]
    A2 --> A3[Leakage-safe features]
    A3 --> A4[Seasonal baseline + tree models]
    A4 --> A5[Chronological backtest]
    A5 --> A6[Dark Streamlit analytics terminal]
  end
  subgraph GRIDWISE[ GRIDWISE - AI Research ]
    B1[PDF / CSV / TXT / MD] --> B2[Parsing + provenance]
    B2 --> B3[Chunking + fingerprints]
    B3 --> B4[SQLite FTS or Chroma semantic retrieval]
    B4 --> B5[LLM grounded synthesis + JSON extraction]
    B5 --> B6[Citations + evidence register]
  end
  A6 -. market questions .-> B6
```

The applications are intentionally separate deployables. AETHER owns numerical time-series modelling; GRIDWISE owns document-grounded research. GRIDWISE can optionally use semantic embeddings, while its default lexical backend remains lightweight and inspectable.
