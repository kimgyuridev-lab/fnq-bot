from datetime import datetime

from pydantic import BaseModel, Field


class SessionCreateRequest(BaseModel):
    user_type: str = Field(default="GENERAL", examples=["GENERAL", "TEEN", "FOREIGNER"])


class SessionCreateResponse(BaseModel):
    session_id: str
    user_id: str
    created_at: datetime


class ChatMessageRequest(BaseModel):
    session_id: str
    message: str = Field(min_length=1)


class Source(BaseModel):
    chunk_id: str
    title: str
    score: float


class ChatMessageResponse(BaseModel):
    response: str
    sources: list[Source]


class WeeklyHolidayRequest(BaseModel):
    user_id: str
    hourly_wage: int = Field(gt=0)
    weekly_hours: float = Field(ge=0)
    attended_all_scheduled_days: bool = True


class WeeklyHolidayResponse(BaseModel):
    is_eligible: bool
    calculated_allowance: int
    formula: str
    desc: str
