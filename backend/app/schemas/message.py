from pydantic import BaseModel, Field


class ChatMessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)


class ChatMessageResponse(BaseModel):
    reply: str
    crisis_detected: bool = False

