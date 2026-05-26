from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class RulingBase(BaseModel):
    ruling_number: Optional[str] = None
    ruling_date: Optional[date] = None
    case_ref: Optional[str] = None
    location: Optional[str] = None
    magistrate: Optional[str] = None
    body_text: Optional[str] = None


class RulingCreate(RulingBase):
    pass


class RulingUpdate(RulingBase):
    pass


class RulingResponse(RulingBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ParseOutcome(BaseModel):
    filename: str
    ok: bool
    error_desc: Optional[str] = None
    record: Optional[RulingResponse] = None


class RulingStats(BaseModel):
    total_count: int
    parsed_ok: int
    stored_count: int
    issues: list[str]
