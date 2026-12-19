from contextlib import asynccontextmanager
from datetime import datetime
from enum import Enum

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import DateTime, ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


engine = create_engine("sqlite:///./clinic_appointments.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Provider(Base):
    __tablename__ = "providers"
    provider_id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120))
    specialty: Mapped[str] = mapped_column(String(100))


class Patient(Base):
    __tablename__ = "patients"
    patient_id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120))
    phone: Mapped[str] = mapped_column(String(30))


class Appointment(Base):
    __tablename__ = "appointments"
    appointment_id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("providers.provider_id"))
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.patient_id"))
    starts_at: Mapped[datetime] = mapped_column(DateTime)
    ends_at: Mapped[datetime] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(20), default="booked")
    reason: Mapped[str] = mapped_column(String(300), default="")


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


app = FastAPI(title="Clinic Appointment & Queue API", version="1.0.0", lifespan=lifespan)


class ProviderCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    specialty: str = Field(min_length=2, max_length=100)


class PatientCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=5, max_length=30)


class AppointmentCreate(BaseModel):
    provider_id: int
    patient_id: int
    starts_at: datetime
    ends_at: datetime
    reason: str = Field(default="", max_length=300)


class AppointmentStatus(str, Enum):
    booked = "booked"
    checked_in = "checked_in"
    completed = "completed"
    cancelled = "cancelled"


class AppointmentStatusUpdate(BaseModel):
    status: AppointmentStatus


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/providers", status_code=201)
def add_provider(payload: ProviderCreate, db: Session = Depends(get_db)):
    item = Provider(full_name=payload.full_name.strip(), specialty=payload.specialty.strip())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get("/providers")
def list_providers(db: Session = Depends(get_db)):
    return db.scalars(select(Provider).order_by(Provider.full_name)).all()


@app.post("/patients", status_code=201)
def add_patient(payload: PatientCreate, db: Session = Depends(get_db)):
    item = Patient(full_name=payload.full_name.strip(), phone=payload.phone.strip())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get("/patients")
def list_patients(db: Session = Depends(get_db)):
    return db.scalars(select(Patient).order_by(Patient.full_name)).all()


@app.post("/appointments", status_code=201)
def book_appointment(payload: AppointmentCreate, db: Session = Depends(get_db)):
    if payload.ends_at <= payload.starts_at:
        raise HTTPException(422, "Appointment end must be after its start.")
    if db.get(Provider, payload.provider_id) is None:
        raise HTTPException(404, "Provider not found.")
    if db.get(Patient, payload.patient_id) is None:
        raise HTTPException(404, "Patient not found.")

    overlapping = db.scalar(
        select(Appointment).where(
            Appointment.provider_id == payload.provider_id,
            Appointment.status.in_([ "booked", "checked_in" ]),
            Appointment.starts_at < payload.ends_at,
            Appointment.ends_at > payload.starts_at,
        )
    )
    if overlapping:
        raise HTTPException(409, "Provider already has an appointment during that time.")

    item = Appointment(**payload.model_dump(), status="booked")
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get("/appointments")
def list_appointments(
    provider_id: int | None = None,
    patient_id: int | None = None,
    db: Session = Depends(get_db),
):
    query = select(Appointment).order_by(Appointment.starts_at)
    if provider_id is not None:
        query = query.where(Appointment.provider_id == provider_id)
    if patient_id is not None:
        query = query.where(Appointment.patient_id == patient_id)
    return db.scalars(query).all()


@app.patch("/appointments/{appointment_id}/status")
def update_appointment_status(
    appointment_id: int,
    payload: AppointmentStatusUpdate,
    db: Session = Depends(get_db),
):
    item = db.get(Appointment, appointment_id)
    if item is None:
        raise HTTPException(404, "Appointment not found.")
    allowed = {
        "booked": {"checked_in", "cancelled"},
        "checked_in": {"completed"},
        "completed": set(),
        "cancelled": set(),
    }
    if payload.status.value not in allowed[item.status]:
        raise HTTPException(409, f"Cannot move appointment from {item.status} to {payload.status.value}.")
    item.status = payload.status.value
    db.commit()
    db.refresh(item)
    return item
