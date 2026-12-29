import random
from collections import defaultdict
from contextlib import closing
from itertools import accumulate

import database

SHARES = {"classic": 70, "community": 15, "meme": 5, "limbus": 5, "lewd": 5}
LIMBUS = {"canto10", "sinners", "factions", "ego", "statuses"}
_cache = None


def table(weights):
    return tuple(weights), tuple(accumulate(weights.values()))


def pick_weighted(entry):
    items, totals = entry
    return random.choices(items, cum_weights=totals)[0]


def reload_cache():
    global _cache
    groups = {"prefix": defaultdict(dict), "suffix": defaultdict(dict)}
    with closing(database.connect()) as db:
        for pool, side, word, weight in db.execute("""
            SELECT p.name, v.type, v.word, v.weight
            FROM vocabulary v JOIN pools p ON p.id = v.pool_id
            WHERE p.enabled = 1
        """):
            if pool in LIMBUS:
                pool = "limbus"
            words = groups[side][pool]
            words[word] = words.get(word, 0) + weight

    cache = {}
    for side, pools in groups.items():
        if not pools:
            raise ValueError(f"No enabled {side} words.")
        cache[side] = {name: table(words) for name, words in pools.items()}
    _cache = cache


def select_pools(enabled):
    if _cache is None:
        reload_cache()
    snapshot = _cache
    selected = {}
    for side, words in snapshot.items():
        shares = {name: weight for name, weight in SHARES.items()
                  if name in enabled and name in words}
        if not shares:
            raise ValueError(f"No usable {side} pool. Try /pools toggle:reset.")
        selected[side] = table(shares), words
    return selected


def roll(side, selected=None):
    if selected is None:
        selected = select_pools(SHARES)
    choices, words = selected[side]
    return pick_weighted(words[pick_weighted(choices)])


def generate_parts(selected=None):
    if selected is None:
        selected = select_pools(SHARES)
    return roll("prefix", selected), roll("suffix", selected)


def generate():
    return "".join(generate_parts())


def generate_multiple(amount=1):
    selected = select_pools(SHARES)
    return ["".join(generate_parts(selected)) for _ in range(amount)]
