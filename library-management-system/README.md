# Library Management System

A command-line library management application built with Python and SQLite. It manages a book catalogue, library members, and book borrowing/return transactions.

## Features

- Add books with ISBN, title, author, optional publication year, and copy count
- View the book catalogue and available-copy counts
- Register members with unique email addresses
- View registered members
- Borrow a book for a registered member
- Track active loans and due dates
- Return books and restore available-copy counts
- Validate input and enforce relational database constraints
- Use parameterized SQL queries and transaction-safe database updates

## Technology

- Python 3.10+
- SQLite through Python's built-in `sqlite3` module
- Standard-library `unittest` for tests

No third-party packages are required.

## Run the application

From this project directory:

```bash
python main.py
```

The application creates `library.db` in the project directory and initializes its tables from `schema.sql` on first run.

## Run the tests

```bash
python -m unittest discover -s tests -v
```

The tests use a temporary database and do not modify your working library database.

## Data model

- **books:** ISBN, title, author, publication year, total copies, available copies
- **members:** member ID, full name, unique email, optional phone
- **loans:** loan ID, book ISBN, member ID, borrowed date, due date, return date, and status

Foreign keys link loans to books and members. Database checks protect copy counts and valid loan statuses. Borrowing and returning update the loan record and copy count within a database transaction.

## Project structure

```text
library-management-system/
├── main.py
├── database.py
├── library.py
├── schema.sql
├── tests/
│   └── test_library.py
├── .gitignore
└── README.md
```

## Scope

This is a learning and portfolio project demonstrating relational data management and transaction handling. It is a command-line application; it does not currently include a web interface, authentication, fines, reservations, or role-based access control.

## Author

Elias Abdu — [GitHub profile](https://github.com/elias-lgtm)
