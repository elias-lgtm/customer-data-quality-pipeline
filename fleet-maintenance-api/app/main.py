from contextlib import asynccontextmanager
from datetime import datetime
from enum import Enum

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


engine = create_engine("sqlite:///./fleet.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Vehicle(Base):
    __tablename__ = "vehicles"
    vehicle_id: Mapped[int] = mapped_column(primary_key=True)
    registration_number: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    make: Mapped[str] = mapped_column(String(60))
    model: Mapped[str] = mapped_column(String(60))
    model_year: Mapped[int] = mapped_column(Integer)
    odometer_km: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20), default="available")


class Driver(Base):
    __tablename__ = "drivers"
    driver_id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120))
    license_number: Mapped[str] = mapped_column(String(40), unique=True)
    active: Mapped[bool] = mapped_column(default=True)


class Trip(Base):
    __tablename__ = "trips"
    trip_id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.vehicle_id"))
    driver_id: Mapped[int] = mapped_column(ForeignKey("drivers.driver_id"))
    origin: Mapped[str] = mapped_column(String(160))
    destination: Mapped[str] = mapped_column(String(160))
    starts_at: Mapped[datetime] = mapped_column(DateTime)
    ends_at: Mapped[datetime] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(20), default="scheduled")


class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"
    maintenance_id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.vehicle_id"))
    description: Mapped[str] = mapped_column(String(300))
    scheduled_at: Mapped[datetime] = mapped_column(DateTime)
    estimated_cost: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    status: Mapped[str] = mapped_column(String(20), default="scheduled")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Fleet & Maintenance Management API", version="1.0.0", lifespan=lifespan)


class VehicleCreate(BaseModel):
    registration_number: str = Field(min_length=3, max_length=30)
    make: str = Field(min_length=1, max_length=60)
    model: str = Field(min_length=1, max_length=60)
    model_year: int = Field(ge=1980, le=2035)
    odometer_km: int = Field(default=0, ge=0)


class DriverCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    license_number: str = Field(min_length=3, max_length=40)


class TripCreate(BaseModel):
    vehicle_id: int
    driver_id: int
    origin: str = Field(min_length=2, max_length=160)
    destination: str = Field(min_length=2, max_length=160)
    starts_at: datetime
    ends_at: datetime


class MaintenanceCreate(BaseModel):
    vehicle_id: int
    description: str = Field(min_length=3, max_length=300)
    scheduled_at: datetime
    estimated_cost: float = Field(default=0, ge=0)


class TripStatus(str, Enum):
    in_progress = "in_progress"
    completed = "completed"
    cancelled = "cancelled"


class TripStatusUpdate(BaseModel):
    status: TripStatus
    odometer_after_trip_km: int | None = Field(default=None, ge=0)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/vehicles", status_code=201)
def add_vehicle(payload: VehicleCreate, db: Session = Depends(get_db)):
    vehicle_data = payload.model_dump()
    vehicle_data["registration_number"] = payload.registration_number.strip().upper()
    vehicle = Vehicle(**vehicle_data)
    db.add(vehicle)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(409, "Vehicle registration is already in use or data is invalid.")
    db.refresh(vehicle)
    return vehicle


@app.get("/vehicles")
def list_vehicles(db: Session = Depends(get_db)):
    return db.scalars(select(Vehicle).order_by(Vehicle.registration_number)).all()


@app.post("/drivers", status_code=201)
def add_driver(payload: DriverCreate, db: Session = Depends(get_db)):
    driver = Driver(full_name=payload.full_name.strip(), license_number=payload.license_number.strip().upper())
    db.add(driver)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(409, "Driver license number is already registered.")
    db.refresh(driver)
    return driver


@app.get("/drivers")
def list_drivers(db: Session = Depends(get_db)):
    return db.scalars(select(Driver).order_by(Driver.full_name)).all()


@app.post("/trips", status_code=201)
def schedule_trip(payload: TripCreate, db: Session = Depends(get_db)):
    if payload.ends_at <= payload.starts_at:
        raise HTTPException(422, "Trip end must be after its start.")
    vehicle = db.get(Vehicle, payload.vehicle_id)
    driver = db.get(Driver, payload.driver_id)
    if vehicle is None or driver is None:
        raise HTTPException(404, "Vehicle or driver not found.")
    if vehicle.status != "available" or not driver.active:
        raise HTTPException(409, "Vehicle or driver is not available.")

    existing = db.scalar(
        select(Trip).where(
            Trip.status.in_(["scheduled", "in_progress"]),
            Trip.starts_at < payload.ends_at,
            Trip.ends_at > payload.starts_at,
            ((Trip.vehicle_id == payload.vehicle_id) | (Trip.driver_id == payload.driver_id)),
        )
    )
    if existing:
        raise HTTPException(409, "Vehicle or driver has an overlapping trip.")

    trip = Trip(**payload.model_dump(), status="scheduled")
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip


@app.get("/trips")
def list_trips(status_filter: str | None = None, db: Session = Depends(get_db)):
    query = select(Trip).order_by(Trip.starts_at)
    if status_filter:
        query = query.where(Trip.status == status_filter)
    return db.scalars(query).all()


@app.post("/maintenance", status_code=201)
def schedule_maintenance(payload: MaintenanceCreate, db: Session = Depends(get_db)):
    vehicle = db.get(Vehicle, payload.vehicle_id)
    if vehicle is None:
        raise HTTPException(404, "Vehicle not found.")
    if vehicle.status == "retired":
        raise HTTPException(409, "Retired vehicles cannot be scheduled for maintenance.")
    record = MaintenanceRecord(**payload.model_dump(), status="scheduled")
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/maintenance")
def list_maintenance(db: Session = Depends(get_db)):
    return db.scalars(select(MaintenanceRecord).order_by(MaintenanceRecord.scheduled_at)).all()


@app.patch("/trips/{trip_id}/status")
def update_trip_status(trip_id: int, payload: TripStatusUpdate, db: Session = Depends(get_db)):
    trip = db.get(Trip, trip_id)
    if trip is None:
        raise HTTPException(404, "Trip not found.")
    allowed = {
        "scheduled": {"in_progress", "cancelled"},
        "in_progress": {"completed"},
        "completed": set(),
        "cancelled": set(),
    }
    if payload.status.value not in allowed[trip.status]:
        raise HTTPException(409, "Invalid trip state transition.")
    if payload.status.value == "completed":
        if payload.odometer_after_trip_km is None:
            raise HTTPException(422, "Provide odometer_after_trip_km when completing a trip.")
        vehicle = db.get(Vehicle, trip.vehicle_id)
        if payload.odometer_after_trip_km < vehicle.odometer_km:
            raise HTTPException(422, "Odometer reading cannot move backwards.")
        vehicle.odometer_km = payload.odometer_after_trip_km
    trip.status = payload.status.value
    db.commit()
    db.refresh(trip)
    return trip
