from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.models.video_session import VideoSession
from app.schemas.video_session import VideoSessionCreate, VideoSessionOut, VideoSessionUpdate
from app.services.video_service import end_session

router = APIRouter()


@router.post("", response_model=VideoSessionOut, status_code=201)
def start_video_session(payload: VideoSessionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    session = VideoSession(user_id=user.id, camera_enabled=payload.camera_enabled, microphone_enabled=payload.microphone_enabled, consent_given=payload.consent_given)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.patch("/{session_id}", response_model=VideoSessionOut)
def update_video_session(session_id: int, payload: VideoSessionUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    session = db.scalar(select(VideoSession).where(VideoSession.id == session_id, VideoSession.user_id == user.id))
    if session is None:
        raise HTTPException(status_code=404, detail="Video session not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(session, field, value)
    db.commit()
    db.refresh(session)
    return session


@router.post("/{session_id}/end", response_model=VideoSessionOut)
def finish_video_session(session_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    session = db.scalar(select(VideoSession).where(VideoSession.id == session_id, VideoSession.user_id == user.id))
    if session is None:
        raise HTTPException(status_code=404, detail="Video session not found")
    return end_session(db, session)

