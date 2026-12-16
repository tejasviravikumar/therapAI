from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.schemas.user import SettingsUpdate, UserOut, UserUpdate
from app.services.user_service import get_settings

router = APIRouter()


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.patch("/me", response_model=UserOut)
def update_me(payload: UserUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if payload.name is not None:
        user.name = payload.name.strip()
        db.commit()
        db.refresh(user)
    return user


@router.get("/me/settings")
def read_settings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    value = get_settings(db, user)
    return {"preferences": value.preferences, "privacy_settings": value.privacy_settings}


@router.patch("/me/settings")
def update_settings(payload: SettingsUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    value = get_settings(db, user)
    if payload.preferences is not None:
        value.preferences = {**(value.preferences or {}), **payload.preferences}
    if payload.privacy_settings is not None:
        value.privacy_settings = {**(value.privacy_settings or {}), **payload.privacy_settings}
    db.commit()
    return {"preferences": value.preferences, "privacy_settings": value.privacy_settings}


@router.delete("/me", status_code=204)
def delete_me(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    db.delete(user)
    db.commit()
    return Response(status_code=204)

