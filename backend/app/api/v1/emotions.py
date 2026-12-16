from fastapi import APIRouter, Depends, HTTPException, Request
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.support import EmotionInput
from app.core.config import settings

router = APIRouter()


@router.post("/predict")
async def predict_emotion(payload: EmotionInput, request: Request, user: User = Depends(get_current_user)):
    if len(payload.message) > settings.max_message_chars:
        raise HTTPException(status_code=413, detail="message exceeds the configured size limit")
    predictor = request.app.state.emotion_predictor
    if not predictor.available:
        raise HTTPException(status_code=503, detail="Emotion model artifacts are not installed")
    try:
        from starlette.concurrency import run_in_threadpool
        return await run_in_threadpool(predictor.predict, payload.message)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
