from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String(255))
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    bookings = relationship("EventSlot", back_populates="booked_user")


class EventSlot(Base):
    __tablename__ = "event_slots"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, nullable=False)
    date = Column(String, nullable=False)
    time = Column(String, nullable=False)
    
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    is_booked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    

    booked_user = relationship("User", back_populates="bookings")