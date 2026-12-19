from course import Course
from student import Student


class University:
    """Manage student and course registries and their relationships."""

    def __init__(self, name: str):
        if not name or not name.strip():
            raise ValueError("University name cannot be empty.")

        self.name = name.strip()
        self._students: dict[int, Student] = {}
        self._courses: dict[str, Course] = {}

    def add_student(self, student: Student) -> None:
        if student.student_id in self._students:
            raise ValueError(f"Student ID {student.student_id} already exists.")
        self._students[student.student_id] = student

    def add_course(self, course: Course) -> None:
        code = course.course_code
        if code in self._courses:
            raise ValueError(f"Course {code} already exists.")
        self._courses[code] = course

    def get_student(self, student_id: int) -> Student | None:
        return self._students.get(student_id)

    def get_course(self, course_code: str) -> Course | None:
        return self._courses.get(course_code.strip().upper())

    def enroll_student(self, student_id: int, course_code: str) -> None:
        student = self.get_student(student_id)
        course = self.get_course(course_code)

        if student is None:
            raise ValueError(f"Student ID {student_id} was not found.")
        if course is None:
            raise ValueError(f"Course {course_code} was not found.")
        if student_id in course.student_ids:
            raise ValueError("Student is already enrolled in this course.")

        course._add_student(student_id)
        student._add_course(course.course_code)

    def remove_enrollment(self, student_id: int, course_code: str) -> None:
        student = self.get_student(student_id)
        course = self.get_course(course_code)

        if student is None:
            raise ValueError(f"Student ID {student_id} was not found.")
        if course is None:
            raise ValueError(f"Course {course_code} was not found.")
        if student_id not in course.student_ids:
            raise ValueError("The student is not enrolled in this course.")

        course._remove_student(student_id)
        student._remove_course(course.course_code)

    def remove_student(self, student_id: int) -> None:
        student = self._students.get(student_id)
        if student is None:
            raise ValueError(f"Student ID {student_id} was not found.")

        for course_code in student.enrolled_course_codes:
            self._courses[course_code]._remove_student(student_id)

        del self._students[student_id]

    def remove_course(self, course_code: str) -> None:
        code = course_code.strip().upper()
        course = self._courses.get(code)
        if course is None:
            raise ValueError(f"Course {code} was not found.")

        for student_id in course.student_ids:
            self._students[student_id]._remove_course(code)

        del self._courses[code]

    def list_students(self) -> list[Student]:
        return sorted(self._students.values(), key=lambda item: item.student_id)

    def list_courses(self) -> list[Course]:
        return sorted(self._courses.values(), key=lambda item: item.course_code)

    def students_in_course(self, course_code: str) -> list[Student]:
        course = self.get_course(course_code)
        if course is None:
            raise ValueError(f"Course {course_code} was not found.")
        return [
            self._students[student_id]
            for student_id in course.student_ids
        ]
