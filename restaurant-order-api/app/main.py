from contextlib import asynccontextmanager
from decimal import Decimal
from enum import Enum
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import ForeignKey, Integer, Numeric, String, create_engine, select, update
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


engine = create_engine("sqlite:///./restaurant_orders.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class MenuItem(Base):
    __tablename__ = "menu_items"
    item_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    category: Mapped[str] = mapped_column(String(60))
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    available_quantity: Mapped[int] = mapped_column(Integer, default=0)
    active: Mapped[bool] = mapped_column(default=True)


class FoodOrder(Base):
    __tablename__ = "food_orders"
    order_id: Mapped[int] = mapped_column(primary_key=True)
    order_reference: Mapped[str] = mapped_column(String(32), unique=True)
    customer_name: Mapped[str] = mapped_column(String(120))
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    status: Mapped[str] = mapped_column(String(20), default="placed")


class OrderLine(Base):
    __tablename__ = "order_lines"
    line_id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("food_orders.order_id"))
    item_id: Mapped[int] = mapped_column(ForeignKey("menu_items.item_id"))
    quantity: Mapped[int] = mapped_column(Integer)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))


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


app = FastAPI(title="Restaurant Ordering & Kitchen API", version="1.0.0", lifespan=lifespan)


class MenuItemCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    category: str = Field(min_length=2, max_length=60)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    opening_quantity: int = Field(default=0, ge=0)


class OrderLineInput(BaseModel):
    item_id: int
    quantity: int = Field(gt=0, le=50)


class OrderCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=120)
    items: list[OrderLineInput] = Field(min_length=1)


class OrderStatus(str, Enum):
    preparing = "preparing"
    ready = "ready"
    completed = "completed"
    cancelled = "cancelled"


class StatusUpdate(BaseModel):
    status: OrderStatus


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/menu", status_code=201)
def add_menu_item(payload: MenuItemCreate, db: Session = Depends(get_db)):
    item = MenuItem(
        name=payload.name.strip(),
        category=payload.category.strip(),
        price=payload.price,
        available_quantity=payload.opening_quantity,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get("/menu")
def list_menu(db: Session = Depends(get_db)):
    return db.scalars(select(MenuItem).where(MenuItem.active.is_(True)).order_by(MenuItem.category, MenuItem.name)).all()


@app.post("/orders", status_code=201)
def place_order(payload: OrderCreate, db: Session = Depends(get_db)):
    combined: dict[int, int] = {}
    for line in payload.items:
        combined[line.item_id] = combined.get(line.item_id, 0) + line.quantity

    try:
        order = FoodOrder(
            order_reference=f"FOOD-{uuid4().hex[:10].upper()}",
            customer_name=payload.customer_name.strip(),
            total=Decimal("0.00"),
            status="placed",
        )
        db.add(order)
        db.flush()
        total = Decimal("0.00")

        for item_id, quantity in combined.items():
            item = db.get(MenuItem, item_id)
            if item is None or not item.active:
                raise HTTPException(404, f"Menu item {item_id} is unavailable.")
            result = db.execute(
                update(MenuItem)
                .where(MenuItem.item_id == item_id, MenuItem.active.is_(True), MenuItem.available_quantity >= quantity)
                .values(available_quantity=MenuItem.available_quantity - quantity)
            )
            if result.rowcount != 1:
                raise HTTPException(409, f"Not enough stock for {item.name}.")
            total += item.price * quantity
            db.add(OrderLine(order_id=order.order_id, item_id=item_id, quantity=quantity, unit_price=item.price))

        order.total = total
        db.commit()
        db.refresh(order)
        return order
    except HTTPException:
        db.rollback()
        raise


@app.get("/orders")
def list_orders(status_filter: str | None = None, db: Session = Depends(get_db)):
    query = select(FoodOrder).order_by(FoodOrder.order_id.desc())
    if status_filter:
        query = query.where(FoodOrder.status == status_filter)
    return db.scalars(query).all()


@app.patch("/orders/{order_id}/status")
def update_order_status(order_id: int, payload: StatusUpdate, db: Session = Depends(get_db)):
    order = db.get(FoodOrder, order_id)
    if order is None:
        raise HTTPException(404, "Order not found.")

    transitions = {
        "placed": {"preparing", "cancelled"},
        "preparing": {"ready", "cancelled"},
        "ready": {"completed"},
        "completed": set(),
        "cancelled": set(),
    }
    target = payload.status.value
    if target not in transitions[order.status]:
        raise HTTPException(409, f"Invalid order transition: {order.status} to {target}.")

    if target == "cancelled":
        lines = db.scalars(select(OrderLine).where(OrderLine.order_id == order_id)).all()
        for line in lines:
            item = db.get(MenuItem, line.item_id)
            item.available_quantity += line.quantity

    order.status = target
    db.commit()
    db.refresh(order)
    return order
