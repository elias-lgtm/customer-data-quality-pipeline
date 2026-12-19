from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import models, schemas


CENT = Decimal("0.01")


def cash(value) -> Decimal:
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def commit_or_conflict(db: Session, detail: str):
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail=detail) from error


def create_account(db: Session, payload: schemas.AccountCreate):
    account = models.Account(
        account_number=payload.account_number.strip(),
        owner_name=payload.owner_name.strip(),
        email=str(payload.email).lower(),
        currency=payload.currency,
        balance=cash(payload.opening_balance),
        status="active",
    )
    if not account.account_number or not account.owner_name:
        raise HTTPException(status_code=422, detail="Account number and owner name are required.")
    db.add(account)
    commit_or_conflict(db, "Account number or email is already registered.")
    db.refresh(account)

    if account.balance > 0:
        db.add(models.LedgerEntry(
            account_id=account.account_id,
            entry_type="deposit",
            amount=account.balance,
            reference=str(uuid4()),
            memo="Opening balance",
            created_at=datetime.now(timezone.utc).isoformat(),
        ))
        db.commit()
    return account


def get_account_or_404(db: Session, account_id: int):
    account = db.get(models.Account, account_id)
    if account is None:
        raise HTTPException(status_code=404, detail="Account not found.")
    if account.status != "active":
        raise HTTPException(status_code=409, detail="Account is not active.")
    return account


def deposit(db: Session, account_id: int, payload: schemas.AmountRequest):
    account = get_account_or_404(db, account_id)
    amount = cash(payload.amount)
    account.balance = cash(account.balance) + amount
    db.add(models.LedgerEntry(
        account_id=account_id,
        entry_type="deposit",
        amount=amount,
        reference=str(uuid4()),
        memo=payload.memo,
        created_at=datetime.now(timezone.utc).isoformat(),
    ))
    db.commit()
    db.refresh(account)
    return account


def withdraw(db: Session, account_id: int, payload: schemas.AmountRequest):
    account = get_account_or_404(db, account_id)
    amount = cash(payload.amount)
    if cash(account.balance) < amount:
        raise HTTPException(status_code=422, detail="Insufficient funds.")
    account.balance = cash(account.balance) - amount
    db.add(models.LedgerEntry(
        account_id=account_id,
        entry_type="withdrawal",
        amount=amount,
        reference=str(uuid4()),
        memo=payload.memo,
        created_at=datetime.now(timezone.utc).isoformat(),
    ))
    db.commit()
    db.refresh(account)
    return account


def transfer(db: Session, source_account_id: int, payload: schemas.TransferRequest):
    source = get_account_or_404(db, source_account_id)
    destination = (
        db.query(models.Account)
        .filter(models.Account.account_number == payload.destination_account_number.strip())
        .first()
    )
    if destination is None:
        raise HTTPException(status_code=404, detail="Destination account not found.")
    if destination.status != "active":
        raise HTTPException(status_code=409, detail="Destination account is not active.")
    if destination.account_id == source.account_id:
        raise HTTPException(status_code=422, detail="Cannot transfer to the same account.")
    if destination.currency != source.currency:
        raise HTTPException(status_code=422, detail="Transfers require matching currencies.")

    amount = cash(payload.amount)
    if cash(source.balance) < amount:
        raise HTTPException(status_code=422, detail="Insufficient funds.")

    reference = str(uuid4())
    now = datetime.now(timezone.utc).isoformat()

    # Both balances and both ledger entries are committed in one database transaction.
    source.balance = cash(source.balance) - amount
    destination.balance = cash(destination.balance) + amount
    db.add_all([
        models.LedgerEntry(
            account_id=source.account_id,
            entry_type="transfer_out",
            amount=amount,
            reference=reference,
            related_account_id=destination.account_id,
            memo=payload.memo,
            created_at=now,
        ),
        models.LedgerEntry(
            account_id=destination.account_id,
            entry_type="transfer_in",
            amount=amount,
            reference=reference,
            related_account_id=source.account_id,
            memo=payload.memo,
            created_at=now,
        ),
    ])
    db.commit()
    db.refresh(source)
    db.refresh(destination)
    return {"reference": reference, "source": source, "destination": destination}
