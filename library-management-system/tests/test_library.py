import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from database import DatabaseManager
from library import LibraryService


class LibraryServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = Path(self.temp_dir.name) / "test_library.db"
        self.database = DatabaseManager(db_path)
        self.library = LibraryService(self.database)

        self.library.add_book("9780000000001", "Test Book", "A. Author", 1)
        self.member_id = self.library.register_member(
            "Test Member", "member@example.com"
        )

    def tearDown(self):
        self.database.close()
        self.temp_dir.cleanup()

    def future_due_date(self):
        return (date.today() + timedelta(days=7)).isoformat()

    def test_add_and_find_book(self):
        book = self.library.find_book("9780000000001")
        self.assertIsNotNone(book)
        self.assertEqual(book["title"], "Test Book")

    def test_borrow_reduces_available_copies(self):
        self.library.borrow_book(
            "9780000000001", self.member_id, self.future_due_date()
        )
        book = self.library.find_book("9780000000001")
        self.assertEqual(book["copies_available"], 0)

    def test_cannot_borrow_when_no_copies_are_available(self):
        self.library.borrow_book(
            "9780000000001", self.member_id, self.future_due_date()
        )
        with self.assertRaises(ValueError):
            self.library.borrow_book(
                "9780000000001", self.member_id, self.future_due_date()
            )

    def test_return_restores_available_copy(self):
        loan_id = self.library.borrow_book(
            "9780000000001", self.member_id, self.future_due_date()
        )
        self.library.return_book(loan_id)
        book = self.library.find_book("9780000000001")
        self.assertEqual(book["copies_available"], 1)

    def test_cannot_return_same_loan_twice(self):
        loan_id = self.library.borrow_book(
            "9780000000001", self.member_id, self.future_due_date()
        )
        self.library.return_book(loan_id)
        with self.assertRaises(ValueError):
            self.library.return_book(loan_id)


if __name__ == "__main__":
    unittest.main()
