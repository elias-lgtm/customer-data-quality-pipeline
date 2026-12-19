from pydantic import BaseModel, ConfigDict, Field


class StudentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    age: int = Field(ge=18)


class StudentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    age: int | None = Field(default=None, ge=18)


class StudentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    student_id: int
    name: str
    age: int


class CourseCreate(BaseModel):
    course_code: str = Field(min_length=1, max_length=20)
    course_title: str = Field(min_length=1, max_length=160)
    credit_hours: int = Field(gt=0)


class CourseUpdate(BaseModel):
    course_code: str | None = Field(default=None, min_length=1, max_length=20)
    course_title: str | None = Field(default=None, min_length=1, max_length=160)
    credit_hours: int | None = Field(default=None, gt=0)


class CourseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    course_id: int
    course_code: str
    course_title: str
    credit_hours: int


class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int


class EnrollmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    enrollment_id: int
    student_id: int
    course_id: int
