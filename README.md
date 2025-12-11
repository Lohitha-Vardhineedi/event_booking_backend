Project: Event Booking Backend
Tech: FastAPI, SQLAlchemy, JWT Auth, Python 3.13.2

Project Structure:
event-booking-backend/
 crud.py
 database.py
 dependencies.py
 main.py
 models.py
 schemas.py
 utils.py
 requirements.txt
 README.md
 event_booking.db

Overview:
This backend provides REST APIs for an Event Booking Web Application.
It enables:

User registration & login (JWT-based authentication)

Admin to create event categories & time slots

Users to view available weekly slots

Users to subscribe/unsubscribe to slots

Slots accept only one user

Admin can view all slots and see registered users


For running the server:
uvicorn main:app --reload

it can run on http://127.0.0.1:8000

this is my backend development