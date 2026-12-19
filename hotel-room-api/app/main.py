from contextlib import asynccontextmanager
from datetime import date

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from . import models, schemas, service
from .database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Hotel Room Management API", version="1.0.0", lifespan=lifespan)


@app.get("/")
def root():
    return {"message": "Hotel Room Management API", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/rooms", response_model=schemas.RoomRead, status_code=status.HTTP_201_CREATED)
def add_room(payload: schemas.RoomCreate, db: Session = Depends(get_db)):
    return service.create_room(db, payload)


@app.get("/rooms", response_model=list[schemas.RoomRead])
def list_rooms(db: Session = Depends(get_db)):
    return db.query(models.Room).order_by(models.Room.room_number).all()


@app.post("/guests", response_model=schemas.GuestRead, status_code=status.HTTP_201_CREATED)
def add_guest(payload: schemas.GuestCreate, db: Session = Depends(get_db)):
    return service.create_guest(db, payload)


@app.get("/guests", response_model=list[schemas.GuestRead])
def list_guests(db: Session = Depends(get_db)):
    return db.query(models.Guest).order_by(models.Guest.full_name).all()


@app.get("/availability", response_model=list[schemas.RoomRead])
def check_availability(
    check_in: date,
    check_out: date,
    guests_count: int = Query(default=1, ge=1, le=20),
    db: Session = Depends(get_db),
):
    return service.find_available_rooms(db, check_in, check_out, guests_count)


@app.post(
    "/reservations",
    response_model=schemas.ReservationRead,
    status_code=status.HTTP_201_CREATED,
)
def make_reservation(payload: schemas.ReservationCreate, db: Session = Depends(get_db)):
    return service.create_reservation(db, payload)


@app.get("/reservations", response_model=list[schemas.ReservationRead])
def list_reservations(
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    query = db.query(models.Reservation)
    if status_filter:
        if status_filter not in {"confirmed", "checked_in", "checked_out", "cancelled"}:
            raise HTTPException(status_code=422, detail="Unknown reservation status.")
        query = query.filter(models.Reservation.status == status_filter)
    return query.order_by(models.Reservation.check_in).all()


@app.post("/reservations/{reservation_id}/check-in", response_model=schemas.ReservationRead)
def check_in(reservation_id: int, db: Session = Depends(get_db)):
    return service.change_reservation_status(db, reservation_id, "checked_in")


@app.post("/reservations/{reservation_id}/check-out", response_model=schemas.ReservationRead)
def check_out(reservation_id: int, db: Session = Depends(get_db)):
    return service.change_reservation_status(db, reservation_id, "checked_out")


@app.post("/reservations/{reservation_id}/cancel", response_model=schemas.ReservationRead)
def cancel_reservation(reservation_id: int, db: Session = Depends(get_db)):
    return service.change_reservation_status(db, reservation_id, "cancelled")
