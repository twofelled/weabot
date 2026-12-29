import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().with_name("weapart.db")


def connect():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def initialize():
    with closing(connect()) as db, db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS pools (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE COLLATE NOCASE,
                scale INTEGER NOT NULL DEFAULT 1 CHECK(scale > 0),
                enabled INTEGER NOT NULL DEFAULT 1 CHECK(enabled IN (0, 1))
            );
            CREATE TABLE IF NOT EXISTS vocabulary (
                id INTEGER PRIMARY KEY,
                pool_id INTEGER NOT NULL REFERENCES pools(id),
                type TEXT NOT NULL CHECK(type IN ('prefix','suffix')),
                word TEXT NOT NULL CHECK(length(trim(word)) > 0),
                weight INTEGER NOT NULL CHECK(weight > 0)
            );
            CREATE UNIQUE INDEX IF NOT EXISTS vocabulary_unique_word
                ON vocabulary(pool_id, type, trim(word) COLLATE NOCASE);
            CREATE TABLE IF NOT EXISTS user_pool_preferences (
                user_id INTEGER PRIMARY KEY,
                mask INTEGER NOT NULL CHECK(mask BETWEEN 1 AND 31)
            );
        """)


if __name__ == "__main__":
    initialize()
