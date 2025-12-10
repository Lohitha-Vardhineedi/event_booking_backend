from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class EventSlotBase(BaseModel):
    category: str
    date: str
    time: str


class EventSlotCreate(EventSlotBase):
    pass


class EventSlot(EventSlotBase):
    id: int
    user: Optional[str] = None
    is_booked: bool
    created_at: datetime

    class Config:
        from_attributes = True 
