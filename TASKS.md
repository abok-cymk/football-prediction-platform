
# TASKS — Current status and next steps

Stage 1 (project scaffolding, basic tests, and test runner) is complete.

Remaining high‑priority work (continue in order):

- Stage 2 — Data model & ingestion: schemas, CSV IO, validation.
- Stage 3 — Feature engineering: Elo, form, implied probabilities, feature table.
- Stage 4 — Model training & evaluation: training pipeline, metrics, persist model.
- Stage 5 — Prediction API: `/predict` endpoint and single-match feature builder.
- Stage 6 — Frontend integration: API client, RxJS store, dashboard UI.
- Stage 7/8 — Monitoring & retraining: logging, metrics summary, and retrain CLI.

Developer notes and checkpoints:

- Keep tests passing after each stage; run `uv sync --group dev` then `uv run test` from `backend/` to validate backend tests.
- Use absolute `core.*` imports in tests and code (avoid relative imports from `tests`).
- Persist models and artifacts under `models/`.


