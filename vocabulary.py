from contextlib import closing

import database


DEFAULT_POOLS = {
    "classic": 20,
    "meme": 20,
    "canto10": 1,
    "sinners": 1,
    "factions": 1,
    "ego": 1,
    "statuses": 1,
    "lewd": 2
}


def initialize_pools():
    with closing(database.connect()) as db:
        with db:
            for name, scale in DEFAULT_POOLS.items():
                db.execute("""
                    INSERT INTO pools (name, scale)
                    VALUES (?, ?)
                    ON CONFLICT(name) DO NOTHING
                """, (name, scale))


def get_pools():
    with closing(database.connect()) as db:
        rows = db.execute("""
            SELECT *
            FROM pools
            ORDER BY id
        """).fetchall()

        return [dict(row) for row in rows]


def get_pool_id(db, pool):
    row = db.execute("""
        SELECT id
        FROM pools
        WHERE name = ?
    """, (pool,)).fetchone()

    if row is None:
        raise ValueError(f"Unknown pool: {pool}")

    return row["id"]


def add_word(pool, word_type, word, weight=1):
    if word_type not in ("prefix", "suffix"):
        raise ValueError("Invalid word type.")

    if type(weight) is not int or weight < 1:
        raise ValueError("Weight must be a positive integer.")

    if not word.strip():
        raise ValueError("Word cannot be empty.")

    with closing(database.connect()) as db:
        with db:
            pool_id = get_pool_id(db, pool)

            cursor = db.execute("""
                INSERT INTO vocabulary
                    (pool_id, type, word, weight)
                VALUES (?, ?, ?, ?)
                ON CONFLICT DO NOTHING
            """, (pool_id, word_type, word, weight))

            return cursor.rowcount == 1


def get_words(pool, word_type):
    with closing(database.connect()) as db:
        pool_id = get_pool_id(db, pool)

        rows = db.execute("""
            SELECT word, weight
            FROM vocabulary
            WHERE pool_id = ? AND type = ?
            ORDER BY id
        """, (pool_id, word_type)).fetchall()

        return {
            row["word"]: row["weight"]
            for row in rows
        }


def update_weight(pool, word_type, word, weight):
    if type(weight) is not int or weight < 1:
        raise ValueError("Weight must be a positive integer.")

    with closing(database.connect()) as db:
        with db:
            pool_id = get_pool_id(db, pool)

            cursor = db.execute("""
                UPDATE vocabulary
                SET weight = ?
                WHERE pool_id = ?
                AND type = ?
                AND trim(word) = trim(?) COLLATE NOCASE
            """, (weight, pool_id, word_type, word))

            return cursor.rowcount == 1


def remove_word(pool, word_type, word):
    with closing(database.connect()) as db:
        with db:
            pool_id = get_pool_id(db, pool)

            cursor = db.execute("""
                DELETE FROM vocabulary
                WHERE pool_id = ?
                AND type = ?
                AND trim(word) = trim(?) COLLATE NOCASE
            """, (pool_id, word_type, word))

            return cursor.rowcount == 1
