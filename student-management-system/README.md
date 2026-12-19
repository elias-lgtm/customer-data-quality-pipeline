# Student Management System

A command-line student record management application built with Python and SQLite.

This project demonstrates practical use of Python functions, relational database operations, parameterized SQL queries, and database exception handling.

## Features

- Register student records
- View all registered students
- Search for a student by ID
- Update a student's age
- Delete a student after confirmation
- Validate required student fields and age constraints
- Handle duplicate IDs, invalid numeric input, and SQLite errors
- Keep records in a local SQLite database between program runs

## Technology

- Python 3
- SQLite (Python's built-in `sqlite3` module)

No third-party Python packages are required.

## Requirements

- Python 3.10 or newer recommended
- A terminal or command prompt

## Run the application

1. Clone or download this repository.
2. Open a terminal in the `student-management-system` folder.
3. Run:

```bash
python main.py
```

The application creates `university.db` in the project folder the first time it runs and creates the `Students` table if it does not already exist.

## Student table

| Column | Type | Constraint |
|---|---|---|
| student_id | INTEGER | Primary key |
| name | TEXT | Required |
| age | INTEGER | Required; must be at least 18 |

## Database safety

- SQL values are passed using parameterized queries (`?` placeholders).
- Database changes are saved with `commit()`.
- Failed operations are rolled back.
- The SQLite connection is closed when the application exits.
- The age rule and unique student ID are enforced by SQLite constraints.

## Project structure

```text
student-management-system/
├── main.py
├── schema.sql
├── .gitignore
└── README.md
```

## Scope and next steps

The current implementation manages student records only. Course management and student enrollment are not yet implemented in this repository. Planned improvements include automated tests, a more modular application structure, and integration with course and enrollment records.

## Author

Elias Abdu — [GitHub profile](https://github.com/elias-lgtm)
