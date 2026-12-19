from datetime import date, timedelta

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


def setup_room_and_guest(client):
    room = client.post(
        "/rooms",
        json={
            "room_number": "101",
            "room_type": "Standard",
            "capacity": 2,
            "nightly_rate": "1200.00",
        },
    )
    guest = client.post(
        "/guests",
        json={"full_name": "Test Guest", "email": "guest@example.com"},
    )
    assert room.status_code == 201
    assert guest.status_code == 201
    return room.json(), guest.json()


def future_dates():
    start = date.today() + timedelta(days=10)
    end = start + timedelta(days=2)
    return start.isoformat(), end.isoformat()


def make_reservation(client, room, guest, check_in, check_out):
    return client.post(
        "/reservations",
        json={
            "room_id": room["room_id"],
            "guest_id": guest["guest_id"],
            "check_in": check_in,
            "check_out": check_out,
            "guests_count": 2,
        },
    )


def test_create_reservation_calculates_total(client):
    room, guest = setup_room_and_guest(client)
    check_in, check_out = future_dates()
    response = make_reservation(client, room, guest, check_in, check_out)
    assert response.status_code == 201
    assert response.json()["total_amount"] == "2400.00"


def test_overlapping_reservation_is_rejected(client):
    room, guest = setup_room_and_guest(client)
    check_in, check_out = future_dates()
    assert make_reservation(client, room, guest, check_in, check_out).status_code == 201

    overlap_start = (date.fromisoformat(check_in) + timedelta(days=1)).isoformat()
    overlap_end = (date.fromisoformat(check_out) + timedelta(days=1)).isoformat()
    response = make_reservation(client, room, guest, overlap_start, overlap_end)
    assert response.status_code == 409


def test_reservation_status_lifecycle(client):
    room, guest = setup_room_and_guest(client)
    check_in, check_out = future_dates()
    reservation = make_reservation(client, room, guest, check_in, check_out).json()
    reservation_id = reservation["reservation_id"]

    checked_in = client.post(f"/reservations/{reservation_id}/check-in")
    assert checked_in.status_code == 200
    checked_out = client.post(f"/reservations/{reservation_id}/check-out")
    assert checked_out.status_code == 200
    assert checked_out.json()["status"] == "checked_out"


def test_checkout_must_be_after_checkin(client):
    room, guest = setup_room_and_guest(client)
    check_in, _ = future_dates()
    response = make_reservation(client, room, guest, check_in, check_in)
    assert response.status_code == 422
