from fastapi import APIRouter
from app.api.v1 import auth, chat, conversations, users, video_sessions, emotions, support_chat

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(conversations.router, prefix="/conversations", tags=["conversations"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(support_chat.router, tags=["support chat"])
api_router.include_router(emotions.router, prefix="/emotions", tags=["emotions"])
api_router.include_router(video_sessions.router, prefix="/video-sessions", tags=["video sessions"])

