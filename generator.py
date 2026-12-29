import random

# Temporary vocabulary for testing
PREFIXES = [
    ("Wea", 40),
    ("Weald", 32),
    ("Water", 4),
    ("Wonder", 5),
    ("Womp", 2),
    ("Fell", 2)
]

SUFFIXES = [
    ("part", 40),
    ("mart", 4),
    ("mage", 5),
    ("pan", 4),
    ("pat", 4),
    ("bot", 7)
]


def pick_weighted(pool):
    names, weights = zip(*pool)

    return random.choices(
        names,
        weights=weights,
        k=1
    )[0]


def generate():
    pre = pick_weighted(PREFIXES)
    suf = pick_weighted(SUFFIXES)

    return pre + suf


if __name__ == "__main__":
    for i in range(10):
        print(generate())


def generate_multiple(amount=1):
    results = []

    for i in range(amount):
        results.append(generate())

    return results
