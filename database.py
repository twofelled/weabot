import sqlite3
from pathlib import Path


# Database location
DB_PATH = Path(__file__).parent / "weapart.db"


def connect():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize():
    db = connect()

    try:
        with db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS pools (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    scale INTEGER NOT NULL CHECK(scale > 0),
                    enabled INTEGER NOT NULL DEFAULT 1
                        CHECK(enabled IN (0, 1))
                )
            """)

            db.execute("""
                CREATE TABLE IF NOT EXISTS vocabulary (
                    id INTEGER PRIMARY KEY,
                    pool_id INTEGER NOT NULL,
                    type TEXT NOT NULL
                        CHECK(type IN ('prefix', 'suffix')),
                    word TEXT NOT NULL
                        CHECK(length(trim(word)) > 0),
                    weight INTEGER NOT NULL
                        CHECK(weight > 0),

                    FOREIGN KEY(pool_id)
                        REFERENCES pools(id),

                    UNIQUE(pool_id, type, word)
                )
            """)

            db.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                vocabulary_unique_word
                ON vocabulary(
                    pool_id,
                    type,
                    trim(word) COLLATE NOCASE
                )
            """)

    finally:
        db.close()


if __name__ == "__main__":
    initialize()
    print("[DB] Database initialized successfully.")
