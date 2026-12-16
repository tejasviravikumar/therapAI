from pydantic import BaseModel, Field


class MessageInput(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    session_id: str | None = Field(default=None, min_length=1, max_length=128)


class EmotionInput(BaseModel):
    message: str = Field(min_length=1, max_length=12000)


class AgentMessageOutput(BaseModel):
    reply: str
    session_id: str
    crisis_detected: bool
    safety_level: str
    emotion: dict | None = None
    dialogue_state: str
