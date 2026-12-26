# Production hardening roadmap

Current deliverable: reproducible research application. Before production deployment:
1. Replace the historical OPSD batch download with versioned, licensed provider APIs and immutable raw snapshots.
2. Record data freshness, missingness, schema changes and source lineage.
3. Add forecast-origin weather forecasts and explicit multi-horizon labels; prevent reanalysis leakage.
4. Add probabilistic forecasts and calibration/coverage evaluation.
5. Add CI, dependency locking, container image scanning, secret management and role-based access.
6. Persist experiment metadata, model versions and data fingerprints; monitor drift and forecast errors.
7. Add service-level objectives, audit logs, alerting, rollback and human approval.
8. Complete commercial validation with an energy-market subject-matter expert. Statistical error reduction is not equivalent to P&L improvement.
