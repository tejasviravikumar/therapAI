# Empath

Empath is a privacy-aware emotional support application. The repository contains the existing React/Vite client, an authenticated FastAPI backend, and a separate training pipeline for a local six-label text emotion classifier. It is not a diagnostic or treatment system. No external LLM or paid AI API is used.

## Backend setup

Use Python 3.11+, configure the existing `backend/.env` with `DATABASE_URL` (Supabase PostgreSQL), `JWT_SECRET_KEY` (32+ characters), `FRONTEND_URL`, and `FRONTEND_ORIGINS`. Optional inference settings are `MODEL_ARTIFACT_DIR` and `EMOTION_UNCERTAINTY_THRESHOLD`. Keep credentials server side.

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API keeps existing JWT authentication and conversation persistence preferences. Temporary chats are volatile; permanent messages are saved only when the existing `save_conversations` setting is enabled. `GET /api/v1/health` reports whether emotion artifacts are loaded.

## Dataset and model training

Place the supplied original `train.txt`, `val.txt`, and `test.txt` at `ml-training/dataset/`. No dataset files are included, and the data must not be fabricated. The loader recognizes tab, semicolon, comma, or pipe delimited rows with one of the six named emotion labels in the final column. Review the actual data format if it does not match that rule; ambiguous input is rejected. Split files remain separate and vocabulary/class weights use training data only.

From repository root:

```powershell
python ml-training/train.py
```

Config is in `ml-training/config/default.json`. Outputs, including weights, vocab, model metadata, and the post-training test evaluation report, are written beneath `ml-training/artifacts/emotion/`. Model inference runs on CPU and loads only a prepared bundle; it never trains during API startup.

To call the model directly after preparing artifacts:

```powershell
$env:MODEL_ARTIFACT_DIR = "..\ml-training\artifacts\emotion"
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Authenticate using the existing login flow, then `POST /api/v1/emotions/predict` with `{"message":"..."}`. Chat endpoints include `POST /api/v1/chat/message`, existing `/api/v1/chat/...` compatibility routes, and `POST/GET/DELETE /api/v1/sessions...`.

PowerShell inference request (replace the token with the access token returned by the existing login endpoint):

```powershell
$headers = @{ Authorization = "Bearer <access-token>" }
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/v1/emotions/predict" -Headers $headers -ContentType "application/json" -Body '{"message":"I feel nervous about tomorrow"}'
```

## Deployment

See [docs/deployment.md](docs/deployment.md) for Supabase migrations, private model artifact deployment, required environment variables, and Render Docker deployment. Architecture, model, agent, and data-retention details are in `docs/`.
