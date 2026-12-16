# Empath backend

FastAPI service integrated with the existing React client, JWT authentication, and Supabase PostgreSQL database. Chat uses reviewed local retrieval/templates and an optional custom PyTorch emotion model; it has no remote LLM dependency.

## Run locally

```powershell
python -m pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Required environment: `DATABASE_URL`, `JWT_SECRET_KEY`. Set `FRONTEND_URL` and `FRONTEND_ORIGINS` for CORS. Optional: `MODEL_ARTIFACT_DIR`, `EMOTION_UNCERTAINTY_THRESHOLD`, `CONTEXT_TTL_SECONDS`, `MAX_MESSAGE_CHARS`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`. Never commit `.env` or expose database/JWT credentials to the browser.

The API will start without trained weights; deterministic chat remains available and the emotion endpoint responds with 503 until compatible artifacts are installed. Run training from repository root as described in `../README.md`; place serving artifacts in the directory configured by `MODEL_ARTIFACT_DIR`.

## Routes

- `POST /api/v1/chat/message` – authenticated support response.
- `POST /api/v1/emotions/predict` – authenticated six-label prediction.
- `POST /api/v1/sessions`, `GET/DELETE /api/v1/sessions/{session_id}` – consent-aware session lifecycle.
- `GET /api/v1/health` – service and emotion artifact status.
- Existing auth, user, chat compatibility, conversation and video routes remain available.

Run `alembic upgrade head` as a deployment release step. Render can build from `backend/Dockerfile`; its `PORT` is honored. User conversations remain governed by the existing `save_conversations` preference. Temporary context expires and is process-local.
