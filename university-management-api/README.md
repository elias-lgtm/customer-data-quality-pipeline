# University Management API

A REST API for managing university students, courses, and enrollments. Built with FastAPI, SQLAlchemy, and SQLite.

## Features

### Students
- Create, list, retrieve, update, and delete students
- Validate names and minimum age

### Courses
- Create, list, retrieve, update, and delete courses
- Enforce unique course codes and positive credit hours

### Enrollments
- Enroll a student in a course
- List enrollments and remove an enrollment
- Prevent duplicate student-course enrollments
- Enforce foreign-key relationships and cascade deletion

## Technology

- Python 3.10+
- FastAPI
- SQLAlchemy 2.x
- SQLite
- Pydantic request and response validation
- Uvicorn ASGI server
- Pytest and HTTPX for API tests

## Setup

From this directory, create and activate a virtual environment.

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app.main:app --reload
```

The API is available at:

- Root: http://127.0.0.1:8000/
- Interactive Swagger documentation: http://127.0.0.1:8000/docs
- ReDoc documentation: http://127.0.0.1:8000/redoc
- Health check: http://127.0.0.1:8000/health

The application creates `university.db` in this project directory and creates missing tables when it starts. Existing rows are not deleted by table initialization.

To use a different SQLAlchemy-supported database URL, set the `DATABASE_URL` environment variable before launching the application. For example, in PowerShell:

```powershell
$env:DATABASE_URL = "sqlite:///C:/path/to/university.db"
```

## Run the tests

From the project directory:

```bash
pytest -q
```

The API tests use an in-memory SQLite database and do not use your regular project database.

## Main endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | API health check |
| POST | /students | Create a student |
| GET | /students | List students |
| GET | /students/{student_id} | Retrieve a student |
| PATCH | /students/{student_id} | Update student fields |
| DELETE | /students/{student_id} | Delete a student |
| POST | /courses | Create a course |
| GET | /courses | List courses |
| GET | /courses/{course_id} | Retrieve a course |
| PATCH | /courses/{course_id} | Update course fields |
| DELETE | /courses/{course_id} | Delete a course |
| POST | /enrollments | Enroll a student in a course |
| GET | /enrollments | List enrollments |
| DELETE | /enrollments/{enrollment_id} | Remove an enrollment |

Open `/docs` to try the endpoints interactively. FastAPI generates the OpenAPI schema and interactive documentation automatically.

## Example requests

Create a student:

```json
{
  "name": "Amina Hassan",
  "age": 21
}
```

Create a course:

```json
{
  "course_code": "CS201",
  "course_title": "Database Systems",
  "credit_hours": 3
}
```

Create an enrollment using the returned student and course IDs:

```json
{
  "student_id": 1,
  "course_id": 1
}
```

## Database design

The project uses three relational tables: `Students`, `Courses`, and `Enrollment`. The enrollment table links students and courses using foreign keys and a unique constraint on the student-course pair.

## Project structure

```text
university-management-api/
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── tests/
│   └── test_api.py
├── requirements.txt
├── schema.sql
└── README.md
```

## Scope

This project provides core student, course, and enrollment management endpoints. It does not currently implement authentication, role-based access, grades, attendance, payments, or a frontend.

## Author

Elias Abdu — https://github.com/elias-lgtm
