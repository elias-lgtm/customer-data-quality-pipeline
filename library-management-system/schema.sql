PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS books (
    isbn TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    publication_year INTEGER,
    copies_total INTEGER NOT NULL CHECK (copies_total > 0),
    copies_available INTEGER NOT NULL CHECK (
        copies_available >= 0 AND copies_available <= copies_total
    )
);

CREATE TABLE IF NOT EXISTS members (
    member_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT
);

CREATE TABLE IF NOT EXISTS loans (
    loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
    isbn TEXT NOT NULL,
    member_id INTEGER NOT NULL,
    borrowed_on TEXT NOT NULL DEFAULT CURRENT_DATE,
    due_date TEXT NOT NULL,
    returned_on TEXT,
    status TEXT NOT NULL DEFAULT 'borrowed'
        CHECK (status IN ('borrowed', 'returned')),
    FOREIGN KEY (isbn) REFERENCES books(isbn) ON DELETE RESTRICT,
    FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE RESTRICT,
    CHECK (returned_on IS NULL OR status = 'returned')
);

CREATE INDEX IF NOT EXISTS idx_loans_status_due_date
ON loans(status, due_date);
