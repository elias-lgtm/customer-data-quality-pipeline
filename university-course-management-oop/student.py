class Student:
    """Represent a university student."""

    def __init__(self, student_id: int, name: str, age: int):
        if student_id <= 0:
            raise ValueError("Student ID must be a positive integer.")
        if not name or not name.strip():
            raise ValueError("Student name cannot be empty.")
        if age < 18:
            raise ValueError("Student age must be at least 18.")

        self.student_id = student_id
        self.name = name.strip()
        self.age = age
        self._enrolled_course_codes: set[str] = set()

    @property
    def enrolled_course_codes(self) -> tuple[str, ...]:
        """Return a read-only view of the student's course codes."""
        return tuple(sorted(self._enrolled_course_codes))

    def _add_course(self, course_code: str) -> None:
        self._enrolled_course_codes.add(course_code)

    def _remove_course(self, course_code: str) -> None:
        self._enrolled_course_codes.discard(course_code)

    def __str__(self) -> str:
        return f"{self.student_id} | {self.name} | Age: {self.age}"
