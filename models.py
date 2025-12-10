from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class EventSlot(Base):
    __tablename__ = "event_slots"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, nullable=False)
    date = Column(String, nullable=False)
    time = Column(String, nullable=False)
    user = Column(String, nullable=True)
    is_booked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
