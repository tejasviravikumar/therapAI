from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.conversation import Conversation
from app.models.user import User


def owned_conversation(db: Session, conversation_id: int, user: User) -> Conversation | None:
    return db.scalar(select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == user.id))

