from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import models, schemas, crud
from database import SessionLocal, engine
from fastapi.middleware.cors import CORSMiddleware

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Allow frontend (Angular) to call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Get all slots
@app.get("/slots", response_model=List[schemas.EventSlot])
def get_slots(db: Session = Depends(get_db)):
    return crud.get_slots(db)

# Create slot (Admin)
@app.post("/slots", response_model=schemas.EventSlot)
def create_slot(slot: schemas.EventSlotCreate, db: Session = Depends(get_db)):
    return crud.create_slot(db, slot)

# Book a slot (User)
@app.post("/book/{slot_id}")
def book_slot(slot_id: int, user: str, db: Session = Depends(get_db)):
    result = crud.book_slot(db, slot_id, user)
    if result is None:
        raise HTTPException(status_code=404, detail="Slot not found")
    if result is False:
        raise HTTPException(status_code=400, detail="Slot already booked")
    return {"message": "Slot booked successfully"}

# Cancel booking
@app.post("/cancel/{slot_id}")
def cancel_booking(slot_id: int, user: str, db: Session = Depends(get_db)):
    result = crud.cancel_booking(db, slot_id, user)
    if result is None:
        raise HTTPException(status_code=400, detail="Cannot cancel booking")
    return {"message": "Booking cancelled successfully"}
