from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User


def register(db: Session, name: str, email: str, password: str) -> tuple[User, str]:
    normalized = email.strip().lower()
    if db.scalar(select(User).where(User.email == normalized)):
        raise ValueError("An account with this email already exists")
    user = User(name=name.strip(), email=normalized, hashed_password=hash_password(password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("An account with this email already exists") from exc
    db.refresh(user)
    return user, create_access_token(user.id)


def login(db: Session, email: str, password: str) -> tuple[User, str]:
    user = db.scalar(select(User).where(User.email == email.strip().lower()))
    if user is None or not verify_password(password, user.hashed_password):
        raise ValueError("Incorrect email or password")
    return user, create_access_token(user.id)

