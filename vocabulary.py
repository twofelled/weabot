from contextlib import closing

import database

DEFAULT_POOLS = {
    "classic": 20, "community": 1, "meme": 20,
    "canto10": 1, "sinners": 1, "factions": 1,
    "ego": 1, "statuses": 1, "lewd": 2,
}


def initialize_pools():
    with closing(database.connect()) as db, db:
        db.executemany(
            "INSERT INTO pools(name, scale) VALUES (?, ?) ON CONFLICT(name) DO NOTHING",
            DEFAULT_POOLS.items(),
        )


def get_pools():
    with closing(database.connect()) as db:
        return [dict(row) for row in db.execute("SELECT * FROM pools ORDER BY id")]


def get_pool_id(db, pool):
    row = db.execute("SELECT id FROM pools WHERE name=?", (pool,)).fetchone()
    if not row:
        raise ValueError(f"Unknown pool: {pool}")
    return row[0]


def get_words(pool, word_type):
    with closing(database.connect()) as db:
        return dict(db.execute(
            "SELECT word, weight FROM vocabulary WHERE pool_id=? AND type=? ORDER BY id",
            (get_pool_id(db, pool), word_type),
        ))


def _write(action, pool, word_type, word, weight=1):
    if word_type not in ("prefix", "suffix") or not word.strip():
        raise ValueError("Enter a prefix or suffix.")
    if type(weight) is not int or weight < 1:
        raise ValueError("Weight must be a positive integer.")
    with closing(database.connect()) as db, db:
        key = (get_pool_id(db, pool), word_type, word)
        where = " WHERE pool_id=? AND type=? AND trim(word)=trim(?) COLLATE NOCASE"
        if action == "add":
            result = db.execute("""
                INSERT INTO vocabulary(pool_id,type,word,weight)
                VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING
            """, (*key, weight))
        elif action == "update":
            result = db.execute("UPDATE vocabulary SET weight=?" + where, (weight, *key))
        elif action == "delete":
            result = db.execute("DELETE FROM vocabulary" + where, key)
        else:
            raise ValueError("Unknown action.")
        return result.rowcount == 1


def add_word(pool, word_type, word, weight=1):
    return _write("add", pool, word_type, word, weight)


def update_weight(pool, word_type, word, weight):
    return _write("update", pool, word_type, word, weight)


def remove_word(pool, word_type, word):
    return _write("delete", pool, word_type, word)
