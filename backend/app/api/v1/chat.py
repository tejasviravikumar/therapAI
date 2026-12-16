import json
import secrets
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from app.agent.memory import memory
from app.agent.context_manager import context
from app.core.dependencies import get_current_user
from app.core.config import settings
from app.core.security import decode_access_token
from app.database.connection import SessionLocal, get_db
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.user import User
from app.schemas.message import ChatMessageRequest, ChatMessageResponse
from app.services.ai_service import ProviderUnavailable, respond, stream_response
from app.services.conversation_service import owned_conversation
from app.services.user_service import get_settings

router = APIRouter()


def _session(db: Session, user: User, session_id: str) -> tuple[str, Conversation | None]:
    try:
        conversation_id = int(session_id)
    except ValueError:
        # Namespaced by user so an arbitrary temporary id cannot expose another
        # account's process-local conversation context.
        return f"user-{user.id}:{session_id}", None
    conversation = owned_conversation(db, conversation_id, user)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Chat session not found")
    return session_id, conversation


@router.post("/sessions", status_code=201)
def create_chat_session(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    settings = get_settings(db, user)
    save_history = bool(settings.privacy_settings.get("save_conversations", False))
    if not save_history:
        return {"session_id": f"temp-{secrets.token_urlsafe(18)}", "history_enabled": False}
    conversation = Conversation(user_id=user.id, history_enabled=True, title="Conversation")
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return {"session_id": str(conversation.id), "id": conversation.id}


@router.post("/{session_id}/messages", response_model=ChatMessageResponse)
async def send_message(session_id: str, payload: ChatMessageRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    key, conversation = _session(db, user, session_id)
    if len(payload.message) > settings.max_message_chars:
        raise HTTPException(status_code=413, detail="message exceeds the configured size limit")
    try:
        reply, crisis = await respond(key, payload.message)
    except ProviderUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    if conversation and conversation.history_enabled:
        if conversation.title == "Conversation":
            conversation.title = payload.message[:60].strip() or "Conversation"
        db.add_all([Message(conversation_id=conversation.id, role="user", content=payload.message), Message(conversation_id=conversation.id, role="assistant", content=reply)])
        db.commit()
    return {"reply": reply, "crisis_detected": crisis}


@router.delete("/sessions/{session_id}", status_code=204)
def delete_chat_session(session_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    key, conversation = _session(db, user, session_id)
    memory.clear(key)
    context.clear(key)
    if conversation:
        db.delete(conversation)
        db.commit()


@router.post("")
async def legacy_chat(payload: dict, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    text = str(payload.get("message", ""))
    if not text.strip():
        raise HTTPException(status_code=422, detail="message is required")
    if len(text) > settings.max_message_chars:
        raise HTTPException(status_code=413, detail="message exceeds the configured size limit")
    raw_id = payload.get("conversation_id")
    key = f"user-{user.id}:{raw_id}" if raw_id else f"user-{user.id}-default"
    conversation = owned_conversation(db, int(raw_id), user) if str(raw_id or "").isdigit() else None
    if raw_id and not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    try:
        reply, _ = await respond(key, text)
    except ProviderUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    if conversation and conversation.history_enabled:
        if conversation.title == "Conversation":
            conversation.title = text[:60].strip() or "Conversation"
        db.add_all([Message(conversation_id=conversation.id, role="user", content=text), Message(conversation_id=conversation.id, role="assistant", content=reply)])
        db.commit()
    return {"reply": reply}


@router.websocket("/ws/{session_id}")
async def chat_websocket(websocket: WebSocket, session_id: str, token: str):
    await websocket.accept()
    db = SessionLocal()
    key = f"unauthenticated:{session_id}"
    try:
        try:
            user = db.get(User, decode_access_token(token))
        except ValueError:
            await websocket.close(code=4401)
            return
        if user is None:
            await websocket.close(code=4401)
            return
        key, conversation = _session(db, user, session_id)
        while True:
            incoming = await websocket.receive_json()
            text = str(incoming.get("message", "")).strip()
            if not text:
                await websocket.send_json({"type": "error", "detail": "message is required"})
                continue
            if len(text) > settings.max_message_chars:
                await websocket.send_json({"type": "error", "detail": "message exceeds the configured size limit"})
                continue
            assembled = []
            try:
                async for chunk in stream_response(key, text):
                    assembled.append(chunk)
                    await websocket.send_json({"type": "chunk", "content": chunk})
            except ProviderUnavailable as exc:
                await websocket.send_json({"type": "error", "detail": str(exc)})
                continue
            reply = "".join(assembled)
            if conversation and conversation.history_enabled:
                db.add_all([Message(conversation_id=conversation.id, role="user", content=text), Message(conversation_id=conversation.id, role="assistant", content=reply)])
                db.commit()
            await websocket.send_json({"type": "done"})
    except WebSocketDisconnect:
        pass
    except HTTPException:
        await websocket.close(code=4404)
    finally:
        memory.clear(key)
        context.clear(key)
        db.close()

