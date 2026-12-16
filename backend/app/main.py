from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi import WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.core.config import settings
    from app.ml.predictor import EmotionPredictor
    from app.services.ai_service import set_predictor
    predictor = EmotionPredictor(settings.model_artifact_dir, settings.emotion_uncertainty_threshold)
    predictor.load()  # No training at startup; safety and deterministic chat work without weights.
    app.state.emotion_predictor = predictor
    set_predictor(predictor)
    yield


app = FastAPI(title="Empath API", version="1.0.0", description="Privacy-aware emotional support companion API", lifespan=lifespan)
logger = logging.getLogger("empath.api")


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled API exception on %s", request.url.path)
    return JSONResponse(status_code=500, content={"detail": "An unexpected server error occurred"})
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["Authorization", "Content-Type"])
app.include_router(api_router, prefix=settings.api_prefix)
# Compatibility routes for the current React client (configured with VITE_API_URL=http://localhost:8000/api).
app.include_router(api_router, prefix="/api")


@app.websocket("/ws/session/{session_id}")
async def legacy_video_chat_socket(websocket: WebSocket, session_id: str, token: str):
    """Compatibility path used by the current frontend while it labels this chat socket as video."""
    from app.agent.memory import memory
    from app.agent.context_manager import context
    from app.core.security import decode_access_token
    from app.database.connection import SessionLocal
    from app.models.conversation import Conversation
    from app.models.user import User
    from app.services.ai_service import ProviderUnavailable, stream_response

    await websocket.accept()
    db = SessionLocal()
    key = f"unauthenticated:{session_id}"
    conversation = None
    try:
        conversation_id = int(session_id)
    except ValueError:
        conversation_id = None
    try:
        try:
            user = db.get(User, decode_access_token(token))
        except ValueError:
            await websocket.close(code=4401)
            return
        if user is None:
            await websocket.close(code=4401)
            return
        if conversation_id is not None:
            conversation = db.query(Conversation).filter_by(id=conversation_id, user_id=user.id).first()
            if conversation is None:
                await websocket.close(code=4404)
                return
            key = str(conversation_id)
        else:
            key = f"user-{user.id}:{session_id}"
        while True:
            incoming = await websocket.receive_json()
            text = str(incoming.get("message", incoming.get("text", ""))).strip()
            if not text:
                await websocket.send_json({"type": "error", "detail": "message is required"})
                continue
            if len(text) > settings.max_message_chars:
                await websocket.send_json({"type": "error", "detail": "message exceeds the configured size limit"})
                continue
            try:
                chunks = []
                async for chunk in stream_response(key, text):
                    chunks.append(chunk)
                    await websocket.send_json({"type": "chunk", "content": chunk})
                # Legacy React client consumes a single completed reply event.
                await websocket.send_json({"type": "reply", "text": "".join(chunks)})
                await websocket.send_json({"type": "done"})
            except ProviderUnavailable as exc:
                await websocket.send_json({"type": "error", "detail": str(exc)})
    except WebSocketDisconnect:
        pass
    finally:
        memory.clear(key)
        context.clear(key)
        db.close()


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}


@app.get("/api/v1/health", tags=["health"])
def versioned_health():
    predictor = getattr(app.state, "emotion_predictor", None)
    return {"status": "ok", "emotion_model": "ready" if predictor and predictor.available else "unavailable"}

