from sqlalchemy.orm import Session
import models, schemas

def get_slots(db: Session):
    return db.query(models.EventSlot).all()

def get_slot_by_id(db: Session, slot_id: int):
    return db.query(models.EventSlot).filter(models.EventSlot.id == slot_id).first()

def create_slot(db: Session, slot: schemas.EventSlotCreate):
    db_slot = models.EventSlot(
        category=slot.category, date=slot.date, time=slot.time
    )
    db.add(db_slot)
    db.commit()
    db.refresh(db_slot)
    return db_slot

def book_slot(db: Session, slot_id: int, user: str):
    slot = get_slot_by_id(db, slot_id)
    if not slot:
        return None
    if slot.is_booked:
        return False
    slot.is_booked = True
    slot.user = user
    db.commit()
    db.refresh(slot)
    return slot

def cancel_booking(db: Session, slot_id: int, user: str):
    slot = get_slot_by_id(db, slot_id)
    if not slot or slot.user != user:
        return None
    slot.is_booked = False
    slot.user = None
    db.commit()
    db.refresh(slot)
    return slot
