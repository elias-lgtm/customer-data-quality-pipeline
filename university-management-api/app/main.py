from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create missing tables without deleting existing records.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="University Management API",
    description=(
        "A REST API for managing students, courses, and student enrollments "
        "using FastAPI and SQLite."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


def commit_or_conflict(db: Session, message: str):
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=message,
        ) from error


@app.get("/", tags=["General"])
def root():
    return {
        "message": "University Management API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["General"])
def health_check():
    return {"status": "ok"}


# -------------------- Students --------------------

@app.post(
    "/students",
    response_model=schemas.StudentRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Students"],
)
def create_student(payload: schemas.StudentCreate, db: Session = Depends(get_db)):
    student = models.Student(name=payload.name.strip(), age=payload.age)
    if not student.name:
        raise HTTPException(status_code=422, detail="Student name cannot be empty.")

    db.add(student)
    commit_or_conflict(db, "A student with that ID or data already exists.")
    db.refresh(student)
    return student


@app.get("/students", response_model=list[schemas.StudentRead], tags=["Students"])
def list_students(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.Student)
        .order_by(models.Student.student_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


@app.get(
    "/students/{student_id}",
    response_model=schemas.StudentRead,
    tags=["Students"],
)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.get(models.Student, student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found.")
    return student


@app.patch(
    "/students/{student_id}",
    response_model=schemas.StudentRead,
    tags=["Students"],
)
def update_student(
    student_id: int,
    payload: schemas.StudentUpdate,
    db: Session = Depends(get_db),
):
    student = db.get(models.Student, student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found.")

    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="Provide at least one field to update.")

    for field, value in changes.items():
        if value is None:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null.")
        if field == "name":
            value = value.strip()
            if not value:
                raise HTTPException(status_code=422, detail="Student name cannot be empty.")
        setattr(student, field, value)

    commit_or_conflict(db, "The student update violates a database constraint.")
    db.refresh(student)
    return student


@app.delete(
    "/students/{student_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Students"],
)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.get(models.Student, student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found.")

    db.delete(student)
    commit_or_conflict(db, "Student could not be deleted.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# -------------------- Courses --------------------

@app.post(
    "/courses",
    response_model=schemas.CourseRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Courses"],
)
def create_course(payload: schemas.CourseCreate, db: Session = Depends(get_db)):
    course_code = payload.course_code.strip().upper()
    course_title = payload.course_title.strip()
    if not course_code or not course_title:
        raise HTTPException(status_code=422, detail="Course code and title are required.")

    course = models.Course(
        course_code=course_code,
        course_title=course_title,
        credit_hours=payload.credit_hours,
    )
    db.add(course)
    commit_or_conflict(db, "A course with that code already exists or the data is invalid.")
    db.refresh(course)
    return course


@app.get("/courses", response_model=list[schemas.CourseRead], tags=["Courses"])
def list_courses(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.Course)
        .order_by(models.Course.course_code)
        .offset(skip)
        .limit(limit)
        .all()
    )


@app.get("/courses/{course_id}", response_model=schemas.CourseRead, tags=["Courses"])
def get_course(course_id: int, db: Session = Depends(get_db)):
    course = db.get(models.Course, course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found.")
    return course


@app.patch("/courses/{course_id}", response_model=schemas.CourseRead, tags=["Courses"])
def update_course(
    course_id: int,
    payload: schemas.CourseUpdate,
    db: Session = Depends(get_db),
):
    course = db.get(models.Course, course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found.")

    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="Provide at least one field to update.")

    for field, value in changes.items():
        if value is None:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null.")
        if field == "course_code":
            value = value.strip().upper()
            if not value:
                raise HTTPException(status_code=422, detail="Course code cannot be empty.")
        elif field == "course_title":
            value = value.strip()
            if not value:
                raise HTTPException(status_code=422, detail="Course title cannot be empty.")
        setattr(course, field, value)

    commit_or_conflict(db, "The course update violates a database constraint.")
    db.refresh(course)
    return course


@app.delete("/courses/{course_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Courses"])
def delete_course(course_id: int, db: Session = Depends(get_db)):
    course = db.get(models.Course, course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found.")

    db.delete(course)
    commit_or_conflict(db, "Course could not be deleted.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# -------------------- Enrollments --------------------

@app.post(
    "/enrollments",
    response_model=schemas.EnrollmentRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Enrollments"],
)
def create_enrollment(
    payload: schemas.EnrollmentCreate,
    db: Session = Depends(get_db),
):
    if db.get(models.Student, payload.student_id) is None:
        raise HTTPException(status_code=404, detail="Student not found.")
    if db.get(models.Course, payload.course_id) is None:
        raise HTTPException(status_code=404, detail="Course not found.")

    enrollment = models.Enrollment(
        student_id=payload.student_id,
        course_id=payload.course_id,
    )
    db.add(enrollment)
    commit_or_conflict(db, "This student is already enrolled in that course.")
    db.refresh(enrollment)
    return enrollment


@app.get(
    "/enrollments",
    response_model=list[schemas.EnrollmentRead],
    tags=["Enrollments"],
)
def list_enrollments(db: Session = Depends(get_db)):
    return (
        db.query(models.Enrollment)
        .order_by(models.Enrollment.enrollment_id)
        .all()
    )


@app.delete(
    "/enrollments/{enrollment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Enrollments"],
)
def delete_enrollment(enrollment_id: int, db: Session = Depends(get_db)):
    enrollment = db.get(models.Enrollment, enrollment_id)
    if enrollment is None:
        raise HTTPException(status_code=404, detail="Enrollment not found.")

    db.delete(enrollment)
    commit_or_conflict(db, "Enrollment could not be deleted.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
