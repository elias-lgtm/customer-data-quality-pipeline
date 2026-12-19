from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class AccountCreate(BaseModel):
    account_number: str = Field(min_length=6, max_length=24)
    owner_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    currency: str = Field(default="ETB", pattern=r"^[A-Z]{3}$")
    opening_balance: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=14, decimal_places=2)


class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    account_id: int
    account_number: str
    owner_name: str
    email: str
    currency: str
    balance: Decimal
    status: str


class AmountRequest(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    memo: str | None = Field(default=None, max_length=250)


class TransferRequest(BaseModel):
    destination_account_number: str = Field(min_length=6, max_length=24)
    amount: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    memo: str | None = Field(default=None, max_length=250)


class LedgerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    entry_id: int
    account_id: int
    entry_type: str
    amount: Decimal
    reference: str
    related_account_id: int | None
    memo: str | None
    created_at: str
