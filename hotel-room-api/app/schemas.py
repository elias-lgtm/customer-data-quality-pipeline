from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RoomCreate(BaseModel):
    room_number: str = Field(min_length=1, max_length=12)
    room_type: str = Field(min_length=2, max_length=40)
    capacity: int = Field(gt=0, le=20)
    nightly_rate: Decimal = Field(ge=0, max_digits=12, decimal_places=2)


class RoomRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    room_id: int
    room_number: str
    room_type: str
    capacity: int
    nightly_rate: Decimal
    is_active: bool


class GuestCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=40)


class GuestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    guest_id: int
    full_name: str
    email: str
    phone: str | None


class ReservationCreate(BaseModel):
    room_id: int
    guest_id: int
    check_in: date
    check_out: date
    guests_count: int = Field(gt=0, le=20)


class ReservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    reservation_id: int
    room_id: int
    guest_id: int
    check_in: date
    check_out: date
    guests_count: int
    total_amount: Decimal
    status: str
