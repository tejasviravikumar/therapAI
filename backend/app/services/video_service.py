from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.video_session import VideoSession


def end_session(db: Session, session: VideoSession) -> VideoSession:
    session.status = "ended"
    session.camera_enabled = False
    session.microphone_enabled = False
    session.ended_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(session)
    return session

