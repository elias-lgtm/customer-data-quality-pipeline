from decimal import Decimal, ROUND_HALF_UP

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import models, schemas


CENT = Decimal("0.01")


def money(value):
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def commit_or_conflict(db: Session, detail: str):
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail=detail) from error


def create_room(db: Session, payload: schemas.RoomCreate):
    room = models.Room(
        room_number=payload.room_number.strip().upper(),
        room_type=payload.room_type.strip(),
        capacity=payload.capacity,
        nightly_rate=money(payload.nightly_rate),
        is_active=True,
    )
    if not room.room_number or not room.room_type:
        raise HTTPException(status_code=422, detail="Room number and type are required.")
    db.add(room)
    commit_or_conflict(db, "Room number already exists or room details are invalid.")
    db.refresh(room)
    return room


def create_guest(db: Session, payload: schemas.GuestCreate):
    guest = models.Guest(
        full_name=payload.full_name.strip(),
        email=str(payload.email).lower(),
        phone=payload.phone.strip() if payload.phone else None,
    )
    if not guest.full_name:
        raise HTTPException(status_code=422, detail="Guest name is required.")
    db.add(guest)
    commit_or_conflict(db, "Guest email is already registered.")
    db.refresh(guest)
    return guest


def find_available_rooms(db: Session, check_in, check_out, guests_count: int):
    if check_out <= check_in:
        raise HTTPException(status_code=422, detail="Check-out must be after check-in.")
    if guests_count < 1:
        raise HTTPException(status_code=422, detail="At least one guest is required.")

    conflicting_ids = (
        db.query(models.Reservation.room_id)
        .filter(
            models.Reservation.status.in_(["confirmed", "checked_in"]),
            models.Reservation.check_in < check_out,
            models.Reservation.check_out > check_in,
        )
        .subquery()
    )
    return (
        db.query(models.Room)
        .filter(
            models.Room.is_active.is_(True),
            models.Room.capacity >= guests_count,
            ~models.Room.room_id.in_(conflicting_ids),
        )
        .order_by(models.Room.room_number)
        .all()
    )


def create_reservation(db: Session, payload: schemas.ReservationCreate):
    if payload.check_out <= payload.check_in:
        raise HTTPException(status_code=422, detail="Check-out must be after check-in.")

    room = db.get(models.Room, payload.room_id)
    if room is None or not room.is_active:
        raise HTTPException(status_code=404, detail="Active room not found.")
    guest = db.get(models.Guest, payload.guest_id)
    if guest is None:
        raise HTTPException(status_code=404, detail="Guest not found.")
    if payload.guests_count > room.capacity:
        raise HTTPException(status_code=422, detail="Guest count exceeds room capacity.")

    available = find_available_rooms(
        db, payload.check_in, payload.check_out, payload.guests_count
    )
    if room.room_id not in {item.room_id for item in available}:
        raise HTTPException(status_code=409, detail="Room is not available for those dates.")

    nights = (payload.check_out - payload.check_in).days
    total = money(Decimal(room.nightly_rate) * nights)
    reservation = models.Reservation(
        room_id=room.room_id,
        guest_id=guest.guest_id,
        check_in=payload.check_in,
        check_out=payload.check_out,
        guests_count=payload.guests_count,
        total_amount=total,
        status="confirmed",
    )
    db.add(reservation)
    commit_or_conflict(db, "Reservation conflicts with an existing booking.")
    db.refresh(reservation)
    return reservation


def change_reservation_status(db: Session, reservation_id: int, target: str):
    reservation = db.get(models.Reservation, reservation_id)
    if reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found.")

    allowed = {
        "confirmed": {"checked_in", "cancelled"},
        "checked_in": {"checked_out"},
        "checked_out": set(),
        "cancelled": set(),
    }
    if target not in allowed[reservation.status]:
        raise HTTPException(status_code=409, detail="Invalid reservation status transition.")

    reservation.status = target
    db.commit()
    db.refresh(reservation)
    return reservation
