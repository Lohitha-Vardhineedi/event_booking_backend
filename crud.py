from sqlalchemy.orm import Session
from models import EventSlot, User
from schemas import EventSlotCreate, UserCreate
from utils import hash_password, verify_password, create_access_token

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def create_user(db: Session, user: UserCreate):
    try:
        existing_user = db.query(User).filter(User.email == user.email).first()
        if existing_user:
            return None
        
        existing_username = db.query(User).filter(User.username == user.username).first()
        if existing_username:
            return {"error": "Username already exists"}
        
        hashed_pwd = hash_password(user.password)
        db_user = User(
            username=user.username,
            email=user.email,
            password=hashed_pwd,
            is_admin=user.is_admin,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    except ValueError as e:
        return {"error": str(e)}
    except Exception as e:
        return {"error": f"Failed to create user: {str(e)}"}


def login_user(db: Session, email: str, password: str):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.password):
        return None
    
    token_data = {
        "sub": user.email,
        "is_admin": user.is_admin,
        "user_id": user.id,
        "username": user.username
    }
    token = create_access_token(token_data)
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "is_admin": user.is_admin
        }
    }


def get_slots(db: Session):
    return db.query(EventSlot).all()


def create_slot(db: Session, slot: EventSlotCreate):
    db_slot = EventSlot(**slot.dict())
    db.add(db_slot)
    db.commit()
    db.refresh(db_slot)
    return db_slot


def book_slot(db: Session, slot_id: int, user_id: int):
    slot = db.query(EventSlot).filter(EventSlot.id == slot_id).first()
    if not slot:
        return None
    if slot.is_booked:
        return False
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None
    
    slot.user_id = user_id
    slot.is_booked = True
    db.commit()
    db.refresh(slot)
    return slot


def cancel_booking(db: Session, slot_id: int, user_id: int):
    slot = db.query(EventSlot).filter(
        EventSlot.id == slot_id, 
        EventSlot.user_id == user_id
    ).first()
    if not slot:
        return None
    
    slot.user_id = None
    slot.is_booked = False
    db.commit()
    db.refresh(slot)
    return slot


def get_user_bookings(db: Session, user_id: int):
    return db.query(EventSlot).filter(EventSlot.user_id == user_id).all()