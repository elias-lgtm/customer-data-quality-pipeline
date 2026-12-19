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

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )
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


def test_create_and_get_student(client):
    response = client.post("/students", json={"name": "Sara", "age": 21})
    assert response.status_code == 201
    student_id = response.json()["student_id"]

    detail = client.get(f"/students/{student_id}")
    assert detail.status_code == 200
    assert detail.json()["name"] == "Sara"


def test_student_age_validation(client):
    response = client.post("/students", json={"name": "John", "age": 16})
    assert response.status_code == 422


def test_create_course_and_enrollment(client):
    student = client.post("/students", json={"name": "Elias", "age": 20})
    course = client.post(
        "/courses",
        json={
            "course_code": "CS101",
            "course_title": "Introduction to Computing",
            "credit_hours": 3,
        },
    )

    assert student.status_code == 201
    assert course.status_code == 201

    enrollment = client.post(
        "/enrollments",
        json={
            "student_id": student.json()["student_id"],
            "course_id": course.json()["course_id"],
        },
    )
    assert enrollment.status_code == 201


def test_duplicate_enrollment_is_rejected(client):
    student = client.post("/students", json={"name": "Maya", "age": 22}).json()
    course = client.post(
        "/courses",
        json={"course_code": "CS202", "course_title": "Networks", "credit_hours": 3},
    ).json()
    payload = {"student_id": student["student_id"], "course_id": course["course_id"]}

    assert client.post("/enrollments", json=payload).status_code == 201
    duplicate = client.post("/enrollments", json=payload)
    assert duplicate.status_code == 409


def test_missing_student_returns_404(client):
    response = client.get("/students/99999")
    assert response.status_code == 404
