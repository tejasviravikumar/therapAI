import secrets
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.agent.context_manager import context
from app.agent.orchestrator import process_message
from app.agent.memory import memory
from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.user import User
from app.models.message import Message
from app.core.config import settings
from app.schemas.support import AgentMessageOutput, MessageInput
from app.services.user_service import get_settings
from app.services.conversation_service import owned_conversation

router = APIRouter()


def _session_key(user: User, session_id: str) -> str:
    return f"user-{user.id}:{session_id}"


@router.post("/sessions", status_code=201)
def create_session(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    settings = get_settings(db, user)
    if settings.privacy_settings.get("save_conversations", False):
        row = Conversation(user_id=user.id, history_enabled=True, title="Conversation")
        db.add(row); db.commit(); db.refresh(row)
        return {"session_id": str(row.id), "history_enabled": True}
    session_id = f"temp-{secrets.token_urlsafe(18)}"
    key = _session_key(user, session_id)
    context.create(key)
    memory.get(key)
    return {"session_id": session_id, "history_enabled": False}


@router.post("/chat/message", response_model=AgentMessageOutput)
async def chat_message(payload: MessageInput, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not payload.message.strip():
        raise HTTPException(status_code=422, detail="message must contain non-whitespace text")
    if len(payload.message) > settings.max_message_chars:
        raise HTTPException(status_code=413, detail="message exceeds the configured size limit")
    session_id = payload.session_id or f"temp-{secrets.token_urlsafe(18)}"
    key = _session_key(user, session_id)
    conversation = None
    if session_id.isdigit():
        conversation = owned_conversation(db, int(session_id), user)
        if conversation is None:
            raise HTTPException(status_code=404, detail="Chat session not found")
        if not conversation.history_enabled:
            raise HTTPException(status_code=403, detail="Conversation persistence is not enabled")
    from starlette.concurrency import run_in_threadpool
    result = await run_in_threadpool(process_message, key, payload.message, request.app.state.emotion_predictor)
    memory.append(key, "user", payload.message)
    memory.append(key, "assistant", result["reply"])
    if conversation is not None:
        if conversation.title == "Conversation": conversation.title = payload.message[:60].strip()
        db.add_all([Message(conversation_id=conversation.id, role="user", content=payload.message),
                    Message(conversation_id=conversation.id, role="assistant", content=result["reply"])])
        db.commit()
    return {**result, "session_id": session_id}


@router.get("/sessions/{session_id}")
def read_session(session_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if session_id.isdigit():
        conversation = owned_conversation(db, int(session_id), user)
        if conversation is None or not conversation.history_enabled: raise HTTPException(status_code=404, detail="Session not found")
        messages = db.scalars(select(Message).where(Message.conversation_id == conversation.id).order_by(Message.created_at, Message.id)).all()
        return {"session_id": session_id, "history_enabled": True, "created_at": conversation.created_at,
                "messages": [{"role": item.role, "text": item.content} for item in messages]}
    key = _session_key(user, session_id)
    if not context.contains(key): raise HTTPException(status_code=404, detail="Session not found or expired")
    return {"session_id": session_id, "history_enabled": False, "active": True}


@router.delete("/sessions/{session_id}", status_code=204)
def delete_session(session_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    key = _session_key(user, session_id)
    context.clear(key); memory.clear(key)
    if session_id.isdigit():
        conversation = owned_conversation(db, int(session_id), user)
        if conversation is None: raise HTTPException(status_code=404, detail="Session not found")
        db.delete(conversation); db.commit()
