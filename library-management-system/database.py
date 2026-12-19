from pathlib import Path
import sqlite3


class DatabaseManager:
    """Owns the SQLite connection and initializes the library schema."""

    def __init__(self, db_path=None):
        self.db_path = (
            Path(db_path) if db_path
            else Path(__file__).resolve().parent / "library.db"
        )
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")

        try:
            schema_path = Path(__file__).resolve().parent / "schema.sql"
            with schema_path.open("r", encoding="utf-8") as schema_file:
                self.connection.executescript(schema_file.read())
        except Exception:
            self.connection.close()
            raise

    def close(self):
        """Close the SQLite connection."""
        self.connection.close()
