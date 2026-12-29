"""One persistent five-bit mask per Discord user, shared across servers."""
from contextlib import closing
import database
import generator

# These are persistent IDs. Don't reorder or renumber them.
BITS = {"classic": 1, "community": 2, "meme": 4, "limbus": 8, "lewd": 16}
ALL = sum(BITS.values())


def initialize():
    database.initialize()


def read_mask(db, user_id):
    row = db.execute("SELECT mask FROM user_pool_preferences WHERE user_id=?",
                     (user_id,)).fetchone()
    return row[0] if row else ALL


def get_mask(user_id):
    with closing(database.connect()) as db:
        return read_mask(db, user_id)


def selection(mask):
    enabled = [name for name, bit in BITS.items() if mask & bit]
    return generator.select_pools(enabled)


def toggle(user_id, name):
    with closing(database.connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        current = read_mask(db, user_id)
        updated = ALL if name == "reset" else current ^ BITS[name]
        if not updated:
            raise ValueError("Keep at least one pool enabled.")
        selection(updated)  # Validate both sides before saving.
        db.execute("""
            INSERT INTO user_pool_preferences(user_id, mask) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET mask=excluded.mask
        """, (user_id, updated))
        return updated


def describe(mask):
    return "\n".join(
        f"{name.title()}  {'ON' if mask & bit else 'OFF'}"
        for name, bit in BITS.items()
    )
