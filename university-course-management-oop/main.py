from course import Course
from student import Student
from university import University


def seed_demo_data(university: University) -> None:
    """Load clearly fictional sample records for a quick demonstration."""
    university.add_student(Student(1001, "Sara Bekele", 20))
    university.add_student(Student(1002, "Daniel Tesfaye", 22))
    university.add_course(Course("CS101", "Introduction to Computing", 3))
    university.add_course(Course("CS202", "Database Systems", 4))


def show_menu() -> None:
    print("\n===== UNIVERSITY COURSE MANAGEMENT =====")
    print("1. Register student")
    print("2. Add course")
    print("3. View students")
    print("4. View courses")
    print("5. Enroll student")
    print("6. Remove enrollment")
    print("7. Search student")
    print("8. View students in a course")
    print("9. Remove student")
    print("10. Exit")


def main() -> None:
    university = University("Example University")
    seed_demo_data(university)

    while True:
        show_menu()
        choice = input("Choose an option (1-10): ").strip()

        try:
            if choice == "1":
                student_id = int(input("Student ID: "))
                name = input("Student name: ")
                age = int(input("Student age: "))
                university.add_student(Student(student_id, name, age))
                print("Student registered.")

            elif choice == "2":
                code = input("Course code: ")
                title = input("Course title: ")
                credits = int(input("Credit hours: "))
                university.add_course(Course(code, title, credits))
                print("Course added.")

            elif choice == "3":
                for student in university.list_students():
                    print(student)

            elif choice == "4":
                for course in university.list_courses():
                    print(course)

            elif choice == "5":
                student_id = int(input("Student ID: "))
                course_code = input("Course code: ")
                university.enroll_student(student_id, course_code)
                print("Enrollment completed.")

            elif choice == "6":
                student_id = int(input("Student ID: "))
                course_code = input("Course code: ")
                university.remove_enrollment(student_id, course_code)
                print("Enrollment removed.")

            elif choice == "7":
                student_id = int(input("Student ID: "))
                student = university.get_student(student_id)
                print(student if student else "Student not found.")

            elif choice == "8":
                course_code = input("Course code: ")
                for student in university.students_in_course(course_code):
                    print(student)

            elif choice == "9":
                student_id = int(input("Student ID: "))
                university.remove_student(student_id)
                print("Student removed.")

            elif choice == "10":
                print("Goodbye.")
                break

            else:
                print("Invalid choice. Select a number from 1 to 10.")

        except ValueError as error:
            print(f"Operation could not be completed: {error}")


if __name__ == "__main__":
    main()
