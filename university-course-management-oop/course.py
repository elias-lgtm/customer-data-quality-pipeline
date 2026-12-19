class Course:
    """Represent a course and its enrolled student IDs."""

    def __init__(self, course_code: str, title: str, credit_hours: int):
        if not course_code or not course_code.strip():
            raise ValueError("Course code cannot be empty.")
        if not title or not title.strip():
            raise ValueError("Course title cannot be empty.")
        if credit_hours <= 0:
            raise ValueError("Credit hours must be positive.")

        self.course_code = course_code.strip().upper()
        self.title = title.strip()
        self.credit_hours = credit_hours
        self._student_ids: set[int] = set()

    @property
    def student_ids(self) -> tuple[int, ...]:
        return tuple(sorted(self._student_ids))

    @property
    def enrollment_count(self) -> int:
        return len(self._student_ids)

    def _add_student(self, student_id: int) -> None:
        self._student_ids.add(student_id)

    def _remove_student(self, student_id: int) -> None:
        self._student_ids.discard(student_id)

    def __str__(self) -> str:
        return (
            f"{self.course_code} | {self.title} | "
            f"{self.credit_hours} credit hours | "
            f"{self.enrollment_count} students"
        )
