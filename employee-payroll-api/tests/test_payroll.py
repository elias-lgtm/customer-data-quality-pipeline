from decimal import Decimal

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


def create_employee(client):
    department = client.post("/departments", json={"name": "Engineering"})
    assert department.status_code == 201
    employee = client.post(
        "/employees",
        json={
            "employee_code": "EMP-001",
            "full_name": "Samira Bekele",
            "email": "samira@example.com",
            "department_id": department.json()["department_id"],
            "monthly_base_salary": "25000.00",
        },
    )
    assert employee.status_code == 201
    return employee.json()["employee_id"]


def test_create_department_and_employee(client):
    employee_id = create_employee(client)
    response = client.get(f"/employees/{employee_id}")
    assert response.status_code == 200
    assert response.json()["employee_code"] == "EMP-001"


def test_payroll_calculation_and_state_transitions(client):
    employee_id = create_employee(client)
    response = client.post(
        "/payroll",
        json={
            "employee_id": employee_id,
            "period": "2026-12",
            "allowances": "1500.00",
            "other_deductions": "500.00",
            "withholding_rate": "0.10",
        },
    )
    assert response.status_code == 201
    payroll = response.json()
    assert Decimal(payroll["gross_pay"]) == Decimal("26500.00")
    assert Decimal(payroll["withholding_amount"]) == Decimal("2650.00")
    assert Decimal(payroll["net_pay"]) == Decimal("23350.00")
    assert payroll["status"] == "draft"

    payroll_id = payroll["payroll_id"]
    approved = client.post(f"/payroll/{payroll_id}/approve")
    assert approved.status_code == 200
    paid = client.post(f"/payroll/{payroll_id}/mark-paid")
    assert paid.status_code == 200
    assert paid.json()["status"] == "paid"


def test_duplicate_payroll_period_is_rejected(client):
    employee_id = create_employee(client)
    payload = {"employee_id": employee_id, "period": "2026-12"}
    assert client.post("/payroll", json=payload).status_code == 201
    duplicate = client.post("/payroll", json=payload)
    assert duplicate.status_code == 409


def test_payroll_cannot_have_negative_net_pay(client):
    employee_id = create_employee(client)
    response = client.post(
        "/payroll",
        json={
            "employee_id": employee_id,
            "period": "2026-12",
            "other_deductions": "30000.00",
        },
    )
    assert response.status_code == 422


def test_paid_payroll_cannot_be_approved_again(client):
    employee_id = create_employee(client)
    payroll = client.post(
        "/payroll",
        json={"employee_id": employee_id, "period": "2026-12"},
    ).json()
    client.post(f"/payroll/{payroll['payroll_id']}/approve")
    client.post(f"/payroll/{payroll['payroll_id']}/mark-paid")
    again = client.post(f"/payroll/{payroll['payroll_id']}/approve")
    assert again.status_code == 409
