from contextlib import asynccontextmanager
from datetime import datetime
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, select, update, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


engine = create_engine("sqlite:///./event_ticketing.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Event(Base):
    __tablename__ = "events"
    event_id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(160))
    venue: Mapped[str] = mapped_column(String(160))
    starts_at: Mapped[datetime] = mapped_column(DateTime)
    ticket_price: Mapped[float] = mapped_column(Numeric(10, 2))
    capacity: Mapped[int] = mapped_column(Integer)
    available_tickets: Mapped[int] = mapped_column(Integer)


class TicketOrder(Base):
    __tablename__ = "ticket_orders"
    order_id: Mapped[int] = mapped_column(primary_key=True)
    booking_reference: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.event_id"))
    customer_name: Mapped[str] = mapped_column(String(120))
    customer_email: Mapped[str] = mapped_column(String(254))
    quantity: Mapped[int] = mapped_column(Integer)
    total_price: Mapped[float] = mapped_column(Numeric(12, 2))
    status: Mapped[str] = mapped_column(String(20), default="reserved")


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


app = FastAPI(title="Event Ticketing & Reservation API", version="1.0.0", lifespan=lifespan)


class EventCreate(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    venue: str = Field(min_length=2, max_length=160)
    starts_at: datetime
    ticket_price: float = Field(gt=0)
    capacity: int = Field(gt=0, le=100000)


class TicketOrderCreate(BaseModel):
    event_id: int
    customer_name: str = Field(min_length=2, max_length=120)
    customer_email: str = Field(min_length=5, max_length=254)
    quantity: int = Field(gt=0, le=20)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/events", status_code=201)
def create_event(payload: EventCreate, db: Session = Depends(get_db)):
    if payload.starts_at <= datetime.now(payload.starts_at.tzinfo):
        raise HTTPException(422, "Event start time must be in the future.")
    event = Event(**payload.model_dump(), available_tickets=payload.capacity)
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


@app.get("/events")
def list_events(db: Session = Depends(get_db)):
    return db.scalars(select(Event).order_by(Event.starts_at)).all()


@app.post("/orders", status_code=201)
def reserve_tickets(payload: TicketOrderCreate, db: Session = Depends(get_db)):
    event = db.get(Event, payload.event_id)
    if event is None:
        raise HTTPException(404, "Event not found.")

    result = db.execute(
        update(Event)
        .where(Event.event_id == payload.event_id, Event.available_tickets >= payload.quantity)
        .values(available_tickets=Event.available_tickets - payload.quantity)
    )
    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(409, "Not enough tickets remain.")

    reference = f"EVT-{uuid4().hex[:10].upper()}"
    order = TicketOrder(
        booking_reference=reference,
        event_id=payload.event_id,
        customer_name=payload.customer_name.strip(),
        customer_email=payload.customer_email.strip().lower(),
        quantity=payload.quantity,
        total_price=event.ticket_price * payload.quantity,
        status="reserved",
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@app.post("/orders/{order_id}/confirm")
def confirm_order(order_id: int, db: Session = Depends(get_db)):
    order = db.get(TicketOrder, order_id)
    if order is None:
        raise HTTPException(404, "Order not found.")
    if order.status != "reserved":
        raise HTTPException(409, "Only reserved orders can be confirmed.")
    order.status = "confirmed"
    db.commit()
    db.refresh(order)
    return order


@app.post("/orders/{order_id}/cancel")
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    order = db.get(TicketOrder, order_id)
    if order is None:
        raise HTTPException(404, "Order not found.")
    if order.status == "cancelled":
        raise HTTPException(409, "Order is already cancelled.")
    if order.status != "reserved":
        raise HTTPException(409, "Only unconfirmed reservations can be cancelled in this demo.")
    event = db.get(Event, order.event_id)
    event.available_tickets += order.quantity
    order.status = "cancelled"
    db.commit()
    db.refresh(order)
    return order
