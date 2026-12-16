# Deployment

## Train and package artifacts

Install backend and training dependencies, put the original split files in `ml-training/dataset/`, then run from the repository root:

```powershell
python ml-training/train.py
```

The command writes a versioned-compatible artifact bundle under `ml-training/artifacts/emotion/`. Review its generated evaluation report; metrics are meaningful only for the supplied data and run. Copy the three serving files (`model.pt`, `vocabulary.json`, `metadata.json`) into the backend artifact directory before image build, or mount a private artifact volume at the configured `MODEL_ARTIFACT_DIR`.

## Render and Supabase

Deploy `backend/` as the Docker build context with `backend/Dockerfile`. Set `DATABASE_URL` to the Supabase PostgreSQL connection string (prefer pooled connection details appropriate to your migration workflow), `JWT_SECRET_KEY` to a random secret of at least 32 characters, and set `FRONTEND_URL` / `FRONTEND_ORIGINS` to the deployed frontend origins. Optional: `MODEL_ARTIFACT_DIR` (defaults to `artifacts/emotion`), `EMOTION_UNCERTAINTY_THRESHOLD`, `CONTEXT_TTL_SECONDS`, `MAX_MESSAGE_CHARS`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`.

Run `alembic upgrade head` as a release/pre-deploy step against Supabase. The API accepts Render's `PORT`, has `/api/v1/health`, and shuts down through FastAPI lifespan. Model weights are not stored in PostgreSQL. Keep `.env` and private artifacts out of source control. The emotion endpoint reports unavailable if no compatible bundle is mounted.
