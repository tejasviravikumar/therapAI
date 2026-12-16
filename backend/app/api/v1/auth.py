from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, ResetPasswordRequest, TokenResponse
from app.schemas.user import UserOut
from app.services.auth_service import login, register

router = APIRouter()


def _response(user: User, token: str) -> dict:
    return {"access_token": token, "token_type": "bearer", "token": token, "user": UserOut.model_validate(user).model_dump(mode="json")}


@router.post("/register", response_model=TokenResponse, status_code=201)
@router.post("/signup", response_model=TokenResponse, status_code=201, include_in_schema=False)
def signup(payload: RegisterRequest, db: Session = Depends(get_db)):
    try:
        user, token = register(db, payload.name, str(payload.email), payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return _response(user, token)


@router.post("/login", response_model=TokenResponse)
def signin(payload: LoginRequest, db: Session = Depends(get_db)):
    try:
        user, token = login(db, str(payload.email), payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc
    return _response(user, token)


@router.post("/logout", status_code=204)
def logout(_: User = Depends(get_current_user)):
    # Bearer tokens are stateless; the client discards the token. Expiry bounds its lifetime.
    return Response(status_code=204)


@router.post("/password-reset/request", status_code=202)
@router.post("/forgot-password", status_code=204, include_in_schema=False)
def request_password_reset():
    # Always respond uniformly to prevent account discovery. Delivery requires an email provider.
    return Response(status_code=204)


@router.post("/password-reset/confirm", status_code=501)
def confirm_password_reset(_: ResetPasswordRequest):
    raise HTTPException(status_code=501, detail="Password reset delivery is not configured. Configure an email provider to enable secure reset links.")

