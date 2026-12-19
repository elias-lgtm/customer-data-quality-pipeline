from datetime import date
import sqlite3


class LibraryService:
    """Business operations for books, members, borrowing, and returns."""

    def __init__(self, database):
        self.database = database
        self.connection = database.connection

    def add_book(self, isbn, title, author, copies_total, publication_year=None):
        isbn = isbn.strip()
        title = title.strip()
        author = author.strip()

        if not isbn or not title or not author:
            raise ValueError("ISBN, title, and author are required.")
        if copies_total < 1:
            raise ValueError("At least one copy is required.")
        if publication_year is not None and not 1000 <= publication_year <= date.today().year:
            raise ValueError("Enter a valid publication year.")

        with self.connection:
            self.connection.execute(
                """
                INSERT INTO books (isbn, title, author, publication_year,
                                   copies_total, copies_available)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (isbn, title, author, publication_year, copies_total, copies_total),
            )

    def list_books(self):
        return self.connection.execute(
            """
            SELECT isbn, title, author, publication_year,
                   copies_total, copies_available
            FROM books
            ORDER BY title COLLATE NOCASE
            """
        ).fetchall()

    def find_book(self, isbn):
        return self.connection.execute(
            "SELECT * FROM books WHERE isbn = ?",
            (isbn.strip(),),
        ).fetchone()

    def register_member(self, full_name, email, phone=None):
        full_name = full_name.strip()
        email = email.strip().lower()

        if not full_name:
            raise ValueError("Member name is required.")
        if not email or "@" not in email or " " in email:
            raise ValueError("Enter a valid email address.")

        with self.connection:
            cursor = self.connection.execute(
                """
                INSERT INTO members (full_name, email, phone)
                VALUES (?, ?, ?)
                """,
                (full_name, email, phone.strip() if phone else None),
            )
            return cursor.lastrowid

    def list_members(self):
        return self.connection.execute(
            """
            SELECT member_id, full_name, email, phone
            FROM members
            ORDER BY full_name COLLATE NOCASE
            """
        ).fetchall()

    def borrow_book(self, isbn, member_id, due_date):
        isbn = isbn.strip()
        try:
            due = date.fromisoformat(due_date)
        except (TypeError, ValueError) as error:
            raise ValueError("Due date must use YYYY-MM-DD format.") from error

        if due <= date.today():
            raise ValueError("Due date must be a future date.")

        with self.connection:
            book = self.connection.execute(
                "SELECT copies_available FROM books WHERE isbn = ?",
                (isbn,),
            ).fetchone()
            if book is None:
                raise ValueError("Book not found.")

            member = self.connection.execute(
                "SELECT member_id FROM members WHERE member_id = ?",
                (member_id,),
            ).fetchone()
            if member is None:
                raise ValueError("Member not found.")

            # The condition protects stock even if two requests arrive close together.
            update = self.connection.execute(
                """
                UPDATE books
                SET copies_available = copies_available - 1
                WHERE isbn = ? AND copies_available > 0
                """,
                (isbn,),
            )
            if update.rowcount != 1:
                raise ValueError("No copies of this book are currently available.")

            cursor = self.connection.execute(
                """
                INSERT INTO loans (isbn, member_id, due_date)
                VALUES (?, ?, ?)
                """,
                (isbn, member_id, due.isoformat()),
            )
            return cursor.lastrowid

    def list_active_loans(self):
        return self.connection.execute(
            """
            SELECT loans.loan_id, books.title, books.isbn,
                   members.full_name, loans.borrowed_on, loans.due_date
            FROM loans
            JOIN books ON books.isbn = loans.isbn
            JOIN members ON members.member_id = loans.member_id
            WHERE loans.status = 'borrowed'
            ORDER BY loans.due_date
            """
        ).fetchall()

    def return_book(self, loan_id):
        with self.connection:
            loan = self.connection.execute(
                "SELECT isbn, status FROM loans WHERE loan_id = ?",
                (loan_id,),
            ).fetchone()

            if loan is None:
                raise ValueError("Loan record not found.")
            if loan["status"] == "returned":
                raise ValueError("This loan has already been returned.")

            self.connection.execute(
                """
                UPDATE loans
                SET status = 'returned', returned_on = ?
                WHERE loan_id = ? AND status = 'borrowed'
                """,
                (date.today().isoformat(), loan_id),
            )
            self.connection.execute(
                """
                UPDATE books
                SET copies_available = copies_available + 1
                WHERE isbn = ?
                """,
                (loan["isbn"],),
            )
