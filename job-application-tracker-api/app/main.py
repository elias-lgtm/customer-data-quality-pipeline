from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
from enum import Enum

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy import Date, DateTime, ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


engine = create_engine("sqlite:///./job_tracker.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Company(Base):
    __tablename__ = "companies"
    company_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    website: Mapped[str] = mapped_column(String(300), default="")


class Application(Base):
    __tablename__ = "applications"
    application_id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id"))
    job_title: Mapped[str] = mapped_column(String(140))
    job_url: Mapped[str] = mapped_column(String(500), default="")
    location: Mapped[str] = mapped_column(String(120), default="")
    work_mode: Mapped[str] = mapped_column(String(20), default="unspecified")
    status: Mapped[str] = mapped_column(String(30), default="saved")
    applied_on: Mapped[date | None] = mapped_column(Date, nullable=True)
    next_follow_up: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class ApplicationEvent(Base):
    __tablename__ = "application_events"
    event_id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(ForeignKey("applications.application_id", ondelete="CASCADE"))
    old_status: Mapped[str] = mapped_column(String(30))
    new_status: Mapped[str] = mapped_column(String(30))
    note: Mapped[str] = mapped_column(String(500), default="")
    changed_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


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


app = FastAPI(title="Job Application Tracker API", version="1.0.0", lifespan=lifespan)


class CompanyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    website: HttpUrl | None = None


class ApplicationCreate(BaseModel):
    company_id: int
    job_title: str = Field(min_length=2, max_length=140)
    job_url: HttpUrl | None = None
    location: str = Field(default="", max_length=120)
    work_mode: str = Field(default="unspecified", pattern="^(remote|hybrid|onsite|unspecified)$")
    applied_on: date | None = None
    next_follow_up: date | None = None


class ApplicationStatus(str, Enum):
    saved = "saved"
    applied = "applied"
    screening = "screening"
    interview = "interview"
    offer = "offer"
    rejected = "rejected"
    withdrawn = "withdrawn"


class StatusChange(BaseModel):
    status: ApplicationStatus
    note: str = Field(default="", max_length=500)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/companies", status_code=201)
def create_company(payload: CompanyCreate, db: Session = Depends(get_db)):
    company = Company(name=payload.name.strip(), website=str(payload.website or ""))
    db.add(company)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(409, "Company may already be registered.")
    db.refresh(company)
    return company


@app.get("/companies")
def list_companies(db: Session = Depends(get_db)):
    return db.scalars(select(Company).order_by(Company.name)).all()


@app.post("/applications", status_code=201)
def create_application(payload: ApplicationCreate, db: Session = Depends(get_db)):
    if db.get(Company, payload.company_id) is None:
        raise HTTPException(404, "Company not found.")
    if payload.applied_on and payload.next_follow_up and payload.next_follow_up < payload.applied_on:
        raise HTTPException(422, "Follow-up date cannot be earlier than application date.")
    item = Application(
        **payload.model_dump(exclude={"job_url"}),
        job_url=str(payload.job_url or ""),
        status="applied" if payload.applied_on else "saved",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    db.add(ApplicationEvent(
        application_id=item.application_id,
        old_status="",
        new_status=item.status,
        note="Application created",
    ))
    db.commit()
    return item


@app.get("/applications")
def list_applications(
    status_filter: str | None = None,
    work_mode: str | None = None,
    db: Session = Depends(get_db),
):
    query = select(Application).order_by(Application.created_at.desc())
    if status_filter:
        query = query.where(Application.status == status_filter)
    if work_mode:
        query = query.where(Application.work_mode == work_mode)
    return db.scalars(query).all()


@app.get("/applications/{application_id}/history")
def application_history(application_id: int, db: Session = Depends(get_db)):
    if db.get(Application, application_id) is None:
        raise HTTPException(404, "Application not found.")
    return db.scalars(
        select(ApplicationEvent)
        .where(ApplicationEvent.application_id == application_id)
        .order_by(ApplicationEvent.changed_at)
    ).all()


@app.patch("/applications/{application_id}/status")
def update_application_status(
    application_id: int,
    payload: StatusChange,
    db: Session = Depends(get_db),
):
    item = db.get(Application, application_id)
    if item is None:
        raise HTTPException(404, "Application not found.")

    old_status = item.status
    new_status = payload.status.value
    terminal = {"offer", "rejected", "withdrawn"}
    if old_status in terminal:
        raise HTTPException(409, "This application is in a terminal status.")
    if old_status == new_status:
        raise HTTPException(409, "Application already has this status.")

    item.status = new_status
    db.add(ApplicationEvent(
        application_id=item.application_id,
        old_status=old_status,
        new_status=new_status,
        note=payload.note,
    ))
    db.commit()
    db.refresh(item)
    return item
