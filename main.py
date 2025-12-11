from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import models, schemas, crud
from database import SessionLocal, engine
from dependencies import get_db, get_current_user, get_current_admin
import traceback

try:
    models.Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully")
except Exception as e:
    print(f"❌ Error creating database tables: {e}")
    traceback.print_exc()

app = FastAPI(
    title="Event Booking API",
    description="API for event slot booking system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def read_root():
    return {"message": "Event Booking API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "Server is running"}

@app.post("/signup", response_model=schemas.UserResponse)
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    try:
        db_user = crud.create_user(db, user)
        if db_user is None:
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )
        if isinstance(db_user, dict) and "error" in db_user:
            raise HTTPException(
                status_code=400,
                detail=db_user["error"]
            )
        return db_user
    except HTTPException:
        raise
    except Exception as e:
        print(f"Signup error: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")



@app.post("/login")
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    try:
        result = crud.login_user(db, user.email, user.password)
        if result is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )
        return result
    except Exception as e:
        print(f"Login error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/slots", response_model=List[schemas.EventSlot])
def get_slots(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    try:
        return crud.get_slots(db)
    except Exception as e:
        print(f"Error in get_slots: {e}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.post("/slots", response_model=schemas.EventSlot)
def create_slot(
    slot: schemas.EventSlotCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin)  # Only admins
):
    try:
        return crud.create_slot(db, slot)
    except Exception as e:
        print(f"Create slot error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/my-bookings", response_model=List[schemas.EventSlot])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    try:
        return crud.get_user_bookings(db, current_user.id)
    except Exception as e:
        print(f"Error in get_my_bookings: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/book/{slot_id}")
def book_slot(
    slot_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Admins cannot book slots"
        )
    
    try:
        result = crud.book_slot(db, slot_id, current_user.id)
        if result is None:
            raise HTTPException(status_code=404, detail="Slot not found")
        if result is False:
            raise HTTPException(status_code=400, detail="Slot already booked")
        
        return {
            "message": "Slot booked successfully",
            "slot_id": slot_id,
            "user_id": current_user.id
        }
    except Exception as e:
        print(f"Book slot error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/cancel/{slot_id}")
def cancel_booking(
    slot_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Admins cannot cancel bookings"
        )
    
    try:
        result = crud.cancel_booking(db, slot_id, current_user.id)
        if result is None:
            raise HTTPException(
                status_code=400,
                detail="Cannot cancel booking - slot not found or you don't own this booking"
            )
        
        return {
            "message": "Booking cancelled successfully",
            "slot_id": slot_id,
            "user_id": current_user.id
        }
    except Exception as e:
        print(f"Cancel booking error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/me", response_model=schemas.UserResponse)
def get_current_user_info(current_user: models.User = Depends(get_current_user)):
    return current_user

@app.get("/test-auth")
def test_auth(current_user: models.User = Depends(get_current_user)):
    return {
        "message": "Authentication successful",
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "email": current_user.email,
            "is_admin": current_user.is_admin
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)