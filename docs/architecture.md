# Application architecture

The existing React client remains in `frontend/`. The backend is the existing authenticated FastAPI service in `backend/`; it continues to use the project's PostgreSQL database, JWT identity, account settings, conversations, and video-session tables. Training code is isolated in `ml-training/` and is never run by the API.

```text
React client -> FastAPI/JWT -> safety assessment -> local emotion predictor (if installed)
                                      |             -> dialogue/context/retrieval/response
                                      +-> consented conversation persistence -> PostgreSQL
ML training splits -> tokenizer/vocabulary -> BiLSTM attention -> versioned local artifacts
```

The classifier and response agent are independent. Safety assessment runs first, and its result has priority over dialogue state and classifier output. Inference uses CPU by default and runs on FastAPI's worker thread for direct prediction requests. The service remains usable for deterministic support and safety handling when no trained checkpoint exists; `/emotions/predict` returns 503 until one is deployed.

Conversation text is held in bounded, expiring process memory unless the user's existing `save_conversations` preference is enabled and a persistent conversation is used. Emotion predictions are not persisted by default. Do not enable prediction persistence without adding an explicit user consent flow. Existing auth IDs and conversation schema use integer keys; new model record IDs are UUIDs to preserve compatibility with current users and data.
