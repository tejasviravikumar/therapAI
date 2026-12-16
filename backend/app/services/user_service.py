from sqlalchemy.orm import Session
from app.models.user import User
from app.models.user_settings import UserSettings


def get_settings(db: Session, user: User) -> UserSettings:
    if user.settings is None:
        user.settings = UserSettings(preferences={}, privacy_settings={"save_conversations": False})
        db.commit()
        db.refresh(user)
    return user.settings

