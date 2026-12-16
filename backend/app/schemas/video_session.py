from datetime import datetime
from pydantic import BaseModel, ConfigDict


class VideoSessionCreate(BaseModel):
    camera_enabled: bool = False
    microphone_enabled: bool = False
    consent_given: bool = False


class VideoSessionUpdate(BaseModel):
    camera_enabled: bool | None = None
    microphone_enabled: bool | None = None
    consent_given: bool | None = None


class VideoSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    camera_enabled: bool
    microphone_enabled: bool
    consent_given: bool
    started_at: datetime
    ended_at: datetime | None

