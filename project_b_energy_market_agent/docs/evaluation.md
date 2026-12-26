# Evaluation plan

Evaluate retrieval and generation separately. Create a gold set spanning demand, renewables, interconnectors, policy, time periods, regions, conflicting sources and unanswerable questions.

- Retrieval: Recall@k, Precision@k, MRR and nDCG; label relevant source passages.
- Generation: claim-level faithfulness, citation precision, citation recall, completeness and contradiction rate.
- Abstention: correct abstention on unanswerable queries; false-answer rate.
- Extraction: JSON validity, field-level exactness, unit/date/region accuracy and source attribution.
- Robustness: prompt injection in documents, malformed PDFs, duplicate files, empty corpus, very long documents and unsupported questions.
- Operations: latency, token usage, cost per query, error rate and user feedback.

Do not publish scores until the test set is labelled and the evaluation has actually run. Compare a retrieval-only baseline against the LLM system.
