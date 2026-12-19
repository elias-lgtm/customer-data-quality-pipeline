from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Student(Base):
    __tablename__ = "Students"
    __table_args__ = (
        CheckConstraint("age >= 18", name="ck_students_age_minimum"),
    )

    student_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)


class Course(Base):
    __tablename__ = "Courses"
    __table_args__ = (
        CheckConstraint("credit_hours > 0", name="ck_courses_positive_credits"),
    )

    course_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    course_code: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    course_title: Mapped[str] = mapped_column(String(160), nullable=False)
    credit_hours: Mapped[int] = mapped_column(Integer, nullable=False)


class Enrollment(Base):
    __tablename__ = "Enrollment"
    __table_args__ = (
        UniqueConstraint("student_id", "course_id", name="uq_student_course"),
    )

    enrollment_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    student_id: Mapped[int] = mapped_column(
        ForeignKey("Students.student_id", ondelete="CASCADE"),
        nullable=False,
    )
    course_id: Mapped[int] = mapped_column(
        ForeignKey("Courses.course_id", ondelete="CASCADE"),
        nullable=False,
    )
