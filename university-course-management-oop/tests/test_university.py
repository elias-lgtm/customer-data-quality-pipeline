import unittest

from course import Course
from student import Student
from university import University


class UniversityTests(unittest.TestCase):
    def setUp(self):
        self.university = University("Test University")
        self.student = Student(101, "Elias Abdu", 20)
        self.course = Course("CS101", "Introduction to Computing", 3)
        self.university.add_student(self.student)
        self.university.add_course(self.course)

    def test_enroll_student_updates_both_sides(self):
        self.university.enroll_student(101, "cs101")
        self.assertEqual(self.student.enrolled_course_codes, ("CS101",))
        self.assertEqual(self.course.student_ids, (101,))

    def test_duplicate_enrollment_is_rejected(self):
        self.university.enroll_student(101, "CS101")
        with self.assertRaises(ValueError):
            self.university.enroll_student(101, "CS101")

    def test_remove_enrollment_updates_both_sides(self):
        self.university.enroll_student(101, "CS101")
        self.university.remove_enrollment(101, "CS101")
        self.assertEqual(self.student.enrolled_course_codes, ())
        self.assertEqual(self.course.student_ids, ())

    def test_removing_student_cleans_course_relationships(self):
        self.university.enroll_student(101, "CS101")
        self.university.remove_student(101)
        self.assertEqual(self.course.student_ids, ())
        self.assertIsNone(self.university.get_student(101))

    def test_duplicate_student_id_is_rejected(self):
        with self.assertRaises(ValueError):
            self.university.add_student(Student(101, "Another Student", 21))

    def test_student_age_validation(self):
        with self.assertRaises(ValueError):
            Student(102, "Teen Student", 17)

    def test_course_credit_validation(self):
        with self.assertRaises(ValueError):
            Course("CS303", "Invalid Course", 0)


if __name__ == "__main__":
    unittest.main()
