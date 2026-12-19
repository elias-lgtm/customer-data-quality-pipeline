from contextlib import asynccontextmanager
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import ForeignKey, Integer, Numeric, String, create_engine, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


engine = create_engine("sqlite:///./inventory.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"
    product_id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    stock_quantity: Mapped[int] = mapped_column(Integer, default=0)


class Sale(Base):
    __tablename__ = "sales"
    sale_id: Mapped[int] = mapped_column(primary_key=True)
    receipt_number: Mapped[str] = mapped_column(String(40), unique=True)
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    status: Mapped[str] = mapped_column(String(20), default="completed")


class SaleLine(Base):
    __tablename__ = "sale_lines"
    line_id: Mapped[int] = mapped_column(primary_key=True)
    sale_id: Mapped[int] = mapped_column(ForeignKey("sales.sale_id", ondelete="CASCADE"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.product_id"))
    quantity: Mapped[int] = mapped_column(Integer)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    line_total: Mapped[Decimal] = mapped_column(Numeric(12, 2))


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


app = FastAPI(title="Inventory & Point of Sale API", version="1.0.0", lifespan=lifespan)


class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=120)
    unit_price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    opening_stock: int = Field(default=0, ge=0)


class ProductRead(BaseModel):
    product_id: int
    sku: str
    name: str
    unit_price: Decimal
    stock_quantity: int


class SaleItemInput(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class SaleCreate(BaseModel):
    items: list[SaleItemInput] = Field(min_length=1)


class SaleRead(BaseModel):
    sale_id: int
    receipt_number: str
    total: Decimal
    status: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/products", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    product = Product(
        sku=payload.sku.strip().upper(),
        name=payload.name.strip(),
        unit_price=payload.unit_price,
        stock_quantity=payload.opening_stock,
    )
    db.add(product)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "SKU already exists or product data is invalid.") from error
    db.refresh(product)
    return product


@app.get("/products", response_model=list[ProductRead])
def list_products(
    low_stock_below: int | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    query = select(Product).order_by(Product.name)
    if low_stock_below is not None:
        query = query.where(Product.stock_quantity <= low_stock_below)
    return db.scalars(query).all()


@app.post("/sales", response_model=SaleRead, status_code=201)
def checkout(payload: SaleCreate, db: Session = Depends(get_db)):
    # Combine repeated product lines before validating/decrementing stock.
    quantities: dict[int, int] = {}
    for item in payload.items:
        quantities[item.product_id] = quantities.get(item.product_id, 0) + item.quantity

    try:
        total = Decimal("0.00")
        sale = Sale(receipt_number=f"POS-{uuid4().hex[:12].upper()}", total=Decimal("0.00"))
        db.add(sale)
        db.flush()

        for product_id, quantity in quantities.items():
            product = db.get(Product, product_id)
            if product is None:
                raise HTTPException(404, f"Product {product_id} not found.")

            # Conditional stock update protects against selling more than available.
            result = db.execute(
                update(Product)
                .where(Product.product_id == product_id, Product.stock_quantity >= quantity)
                .values(stock_quantity=Product.stock_quantity - quantity)
            )
            if result.rowcount != 1:
                raise HTTPException(409, f"Insufficient stock for {product.name}.")

            unit_price = Decimal(product.unit_price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            line_total = unit_price * quantity
            total += line_total
            db.add(SaleLine(
                sale_id=sale.sale_id,
                product_id=product_id,
                quantity=quantity,
                unit_price=unit_price,
                line_total=line_total,
            ))

        sale.total = total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        db.commit()
        db.refresh(sale)
        return sale
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise


@app.get("/sales", response_model=list[SaleRead])
def list_sales(db: Session = Depends(get_db)):
    return db.scalars(select(Sale).order_by(Sale.sale_id.desc())).all()
