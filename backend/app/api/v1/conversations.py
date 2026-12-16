from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.agent.memory import memory
from app.agent.context_manager import context
from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.user import User
from app.schemas.conversation import ConversationCreate, ConversationOut
from app.services.conversation_service import owned_conversation

router = APIRouter()


@router.post("", response_model=ConversationOut, status_code=201)
def create_conversation(payload: ConversationCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    conversation = Conversation(user_id=user.id, title=payload.title or "Conversation", history_enabled=payload.save_history)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


@router.get("", response_model=list[ConversationOut])
def list_conversations(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(select(Conversation).where(Conversation.user_id == user.id, Conversation.history_enabled.is_(True)).order_by(Conversation.updated_at.desc())).all()


@router.get("/{conversation_id}")
def read_conversation(conversation_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    conversation = owned_conversation(db, conversation_id, user)
    if conversation is None or not conversation.history_enabled:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = db.scalars(select(Message).where(Message.conversation_id == conversation.id).order_by(Message.created_at, Message.id)).all()
    return {
        "id": conversation.id,
        "title": conversation.title,
        "messages": [{"id": message.id, "role": message.role, "text": message.content} for message in messages],
    }


@router.delete("/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    conversation = owned_conversation(db, conversation_id, user)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    memory.clear(str(conversation_id))
    context.clear(str(conversation_id))
    memory.clear(f"user-{user.id}:{conversation_id}")
    context.clear(f"user-{user.id}:{conversation_id}")
    db.delete(conversation)
    db.commit()
    return Response(status_code=204)

