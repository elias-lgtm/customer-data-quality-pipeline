from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Query, status
from sqlalchemy.orm import Session

from . import models, schemas, service
from .database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Bank Account API", version="1.0.0", lifespan=lifespan)


@app.get("/")
def root():
    return {"message": "Bank Account API", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/accounts", response_model=schemas.AccountRead, status_code=status.HTTP_201_CREATED)
def create_account(payload: schemas.AccountCreate, db: Session = Depends(get_db)):
    return service.create_account(db, payload)


@app.get("/accounts", response_model=list[schemas.AccountRead])
def list_accounts(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return db.query(models.Account).order_by(models.Account.account_id).offset(skip).limit(limit).all()


@app.get("/accounts/{account_id}", response_model=schemas.AccountRead)
def get_account(account_id: int, db: Session = Depends(get_db)):
    return service.get_account_or_404(db, account_id)


@app.post("/accounts/{account_id}/deposit", response_model=schemas.AccountRead)
def deposit(account_id: int, payload: schemas.AmountRequest, db: Session = Depends(get_db)):
    return service.deposit(db, account_id, payload)


@app.post("/accounts/{account_id}/withdraw", response_model=schemas.AccountRead)
def withdraw(account_id: int, payload: schemas.AmountRequest, db: Session = Depends(get_db)):
    return service.withdraw(db, account_id, payload)


@app.post("/accounts/{account_id}/transfer")
def transfer(account_id: int, payload: schemas.TransferRequest, db: Session = Depends(get_db)):
    result = service.transfer(db, account_id, payload)
    return {
        "reference": result["reference"],
        "source": schemas.AccountRead.model_validate(result["source"]),
        "destination": schemas.AccountRead.model_validate(result["destination"]),
    }


@app.get("/accounts/{account_id}/ledger", response_model=list[schemas.LedgerRead])
def account_ledger(
    account_id: int,
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    service.get_account_or_404(db, account_id)
    return (
        db.query(models.LedgerEntry)
        .filter(models.LedgerEntry.account_id == account_id)
        .order_by(models.LedgerEntry.entry_id.desc())
        .limit(limit)
        .all()
    )
