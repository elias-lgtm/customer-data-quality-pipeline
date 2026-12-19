from pathlib import Path
import sqlite3


DB_PATH = Path(__file__).resolve().parent / "university.db"


def register_student(cursor, connection):
    print("\n--- Register New Student ---")
    student_id = int(input("Enter student ID: "))
    name = input("Enter student name: ").strip()
    age = int(input("Enter student age: "))

    if not name:
        print("Student name cannot be empty.")
        return

    cursor.execute(
        """
        INSERT INTO Students (student_id, name, age)
        VALUES (?, ?, ?)
        """,
        (student_id, name, age),
    )
    connection.commit()
    print(f"Student {name} was registered successfully.")


def view_students(cursor):
    print("\n--- Student List ---")
    cursor.execute(
        "SELECT student_id, name, age FROM Students ORDER BY student_id"
    )
    students = cursor.fetchall()

    if not students:
        print("No students found.")
        return

    for student_id, name, age in students:
        print(f"ID: {student_id} | Name: {name} | Age: {age}")


def search_student(cursor):
    print("\n--- Search Student ---")
    student_id = int(input("Enter student ID: "))

    cursor.execute(
        """
        SELECT student_id, name, age
        FROM Students
        WHERE student_id = ?
        """,
        (student_id,),
    )
    student = cursor.fetchone()

    if student is None:
        print("Student not found.")
        return

    print(f"ID: {student[0]}")
    print(f"Name: {student[1]}")
    print(f"Age: {student[2]}")


def update_student(cursor, connection):
    print("\n--- Update Student Age ---")
    student_id = int(input("Enter student ID: "))
    new_age = int(input("Enter new age: "))

    cursor.execute(
        """
        UPDATE Students
        SET age = ?
        WHERE student_id = ?
        """,
        (new_age, student_id),
    )

    if cursor.rowcount == 0:
        connection.rollback()
        print(f"No student found with ID {student_id}.")
        return

    connection.commit()
    print(f"Student {student_id}'s age was updated to {new_age}.")


def delete_student(cursor, connection):
    print("\n--- Delete Student ---")
    student_id = int(input("Enter student ID: "))
    confirmation = input(
        f"Delete student {student_id}? (yes/no): "
    ).strip().lower()

    if confirmation != "yes":
        print("Deletion cancelled.")
        return

    cursor.execute(
        "DELETE FROM Students WHERE student_id = ?",
        (student_id,),
    )

    if cursor.rowcount == 0:
        connection.rollback()
        print(f"No student found with ID {student_id}.")
        return

    connection.commit()
    print(f"Student {student_id} was deleted.")


def initialize_database(cursor):
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS Students (
            student_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            age INTEGER NOT NULL CHECK (age >= 18)
        )
        """
    )


def main():
    connection = None

    try:
        connection = sqlite3.connect(DB_PATH)
        connection.execute("PRAGMA foreign_keys = ON")
        cursor = connection.cursor()
        initialize_database(cursor)
        connection.commit()

        while True:
            print("\n=== Student Management System ===")
            print("1. Register a student")
            print("2. View all students")
            print("3. Search for a student")
            print("4. Update student age")
            print("5. Delete a student")
            print("6. Exit")

            choice = input("Choose an option (1-6): ").strip()

            try:
                if choice == "1":
                    register_student(cursor, connection)
                elif choice == "2":
                    view_students(cursor)
                elif choice == "3":
                    search_student(cursor)
                elif choice == "4":
                    update_student(cursor, connection)
                elif choice == "5":
                    delete_student(cursor, connection)
                elif choice == "6":
                    print("Goodbye.")
                    break
                else:
                    print("Invalid choice. Select an option from 1 to 6.")

            except ValueError:
                connection.rollback()
                print("Invalid input. Student IDs and ages must be numbers.")
            except sqlite3.IntegrityError as error:
                connection.rollback()
                message = str(error)
                if "UNIQUE constraint failed" in message or "PRIMARY KEY" in message:
                    print("Registration failed: that student ID already exists.")
                elif "CHECK constraint failed" in message:
                    print("Operation failed: student age must be 18 or above.")
                else:
                    print(f"Database constraint error: {error}")
            except sqlite3.Error as error:
                connection.rollback()
                print(f"Database error: {error}")

    except sqlite3.Error as error:
        print(f"Could not open or initialize the database: {error}")

    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()
