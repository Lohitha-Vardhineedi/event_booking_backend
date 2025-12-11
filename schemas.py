# schemas.py
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    username: str
    email: EmailStr


class UserCreate(UserBase):
    password: str
    is_admin: bool = False
    
    @field_validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters')
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: int
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True


class EventSlotBase(BaseModel):
    category: str
    date: str
    time: str


class EventSlotCreate(EventSlotBase):
    pass


class EventSlot(EventSlotBase):
    id: int
    user_id: Optional[int] = None
    is_booked: bool
    created_at: datetime

    class Config:
        from_attributes = True