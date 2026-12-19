import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(test_engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.close()

    TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def make_account(client, number, email, opening_balance):
    response = client.post(
        "/accounts",
        json={
            "account_number": number,
            "owner_name": "Test Customer",
            "email": email,
            "currency": "ETB",
            "opening_balance": opening_balance,
        },
    )
    assert response.status_code == 201
    return response.json()


def test_create_account_and_opening_ledger(client):
    account = make_account(client, "ACCT-1001", "a@example.com", "500.00")
    assert account["balance"] == "500.00"
    ledger = client.get(f"/accounts/{account['account_id']}/ledger")
    assert ledger.status_code == 200
    assert len(ledger.json()) == 1
    assert ledger.json()[0]["entry_type"] == "deposit"


def test_transfer_updates_both_balances_and_ledger(client):
    source = make_account(client, "ACCT-1002", "b@example.com", "500.00")
    destination = make_account(client, "ACCT-1003", "c@example.com", "100.00")

    response = client.post(
        f"/accounts/{source['account_id']}/transfer",
        json={"destination_account_number": "ACCT-1003", "amount": "150.00"},
    )
    assert response.status_code == 200
    assert response.json()["source"]["balance"] == "350.00"
    assert response.json()["destination"]["balance"] == "250.00"

    source_ledger = client.get(f"/accounts/{source['account_id']}/ledger").json()
    destination_ledger = client.get(f"/accounts/{destination['account_id']}/ledger").json()
    assert source_ledger[0]["entry_type"] == "transfer_out"
    assert destination_ledger[0]["entry_type"] == "transfer_in"
    assert source_ledger[0]["reference"] == destination_ledger[0]["reference"]


def test_withdrawal_cannot_overdraw_account(client):
    account = make_account(client, "ACCT-1004", "d@example.com", "25.00")
    response = client.post(
        f"/accounts/{account['account_id']}/withdraw",
        json={"amount": "30.00"},
    )
    assert response.status_code == 422


def test_transfer_requires_matching_currency(client):
    source = make_account(client, "ACCT-1005", "e@example.com", "500.00")
    destination_response = client.post(
        "/accounts",
        json={
            "account_number": "ACCT-1006",
            "owner_name": "Other Currency",
            "email": "f@example.com",
            "currency": "USD",
            "opening_balance": "10.00",
        },
    )
    assert destination_response.status_code == 201

    response = client.post(
        f"/accounts/{source['account_id']}/transfer",
        json={"destination_account_number": "ACCT-1006", "amount": "1.00"},
    )
    assert response.status_code == 422
