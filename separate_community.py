import sys
from collections import Counter
from contextlib import closing
from datetime import datetime
import sqlite3
import database

# Existing pieces keep their weights. New prefixes start at 1.
community = {
    "prefix": "Wuffl Wuffle Fenri Alice Fell Leon Puppy Drone Weasel Wal Walmart".split(),
    "suffix": "wuff wuffle alice fell leon puppy pupper drone bot sel mart".split(),
}
new_prefixes = "Wuffl Fenri Alice Puppy Walmart".split()
meme = {
    "prefix": """
Langen Unit- Blau Kold Kelp Lune Doll Moth
A Argent Art Aurum Back Blaze Blue Boy Cat Clown Cold Crack Crazy Crime Cuprum
Cute Demon Depp Dog Dr._ Dread Dum Fake Fool Frost Fun Gay Grave Great Gun
Hollow Honk Ideal Iron Jest Jolly Kilo Kit Knock Lawyer Lesbian Loopy Lousy
Lumen Molt Mute Nerd Nosy OC OwO Part Pen Per Pilow Pirate Pretty Red Role
Shiver Shop Soul Suf Sulfur Tilt Toon Uma Volt Waldo Walpurgis Walter Wii Womp
Womped Yay
""".split(),
    "suffix": """
kate avi rey reff doll kopf
-san a bad bat bie blast blind blink bloom bloop boba bold bolt bonk boop
brisk bun bunny bus cat chomp chonk chump chunk clash clatter click clink
clown clunk coat coffee coin crack crash crisp crunch daft day ded deep demon
drift drip drop egg elf est eyes flank fling flop flunk fork friend fur gasp
gate ghost glint glitch glomp glorp goo good goose grand grump gtx heart
herald howl hungry iron kronk lol loot mage maiden meow muted nine osty plume
poll pretty research right rip safe sea sec see seven silent
silly six slam smack smelt snack snap snarl snip snort snout song soul spark
spin stinky stuff tail tale tea thump tink torn tour twang whack whirl whist
whomp wish zap
""".split(),
}


def classify(pool, side, word):
    if word in community[side]:
        return "community"
    if word in [item.replace("_", " ") for item in meme[side]]:
        return "meme"
    return pool


def run(db):
    db.execute("BEGIN IMMEDIATE")
    db.execute("INSERT INTO pools(name, scale) VALUES ('community', 1) ON CONFLICT(name) DO NOTHING")
    ids = dict(db.execute("SELECT name, id FROM pools"))
    db.execute("CREATE TABLE IF NOT EXISTS vocabulary_seeds (name TEXT PRIMARY KEY)")
    if db.execute("SELECT 1 FROM vocabulary_seeds WHERE name='community_v2'").fetchone():
        print("Already applied. No changes.")
        return

    def read():
        return db.execute("""
            SELECT p.name, v.type, v.word, v.weight
            FROM vocabulary v JOIN pools p ON p.id=v.pool_id
            WHERE p.name IN ('classic','meme','community')
            ORDER BY v.id
        """).fetchall()

    before = read()
    target = Counter()
    for pool, side, word, weight in before:
        name = classify(pool, side, word)
        target[name, side, word] += weight

    additions = []
    for word in new_prefixes:
        key = ("community", "prefix", word)
        if not any(side == "prefix" and w.casefold() == word.casefold() for _,side,w in target):
            additions.append(word)
            target[key] = 1
    print("New prefixes:", additions)

    for name in ("classic", "community", "meme"):
        for side in ("prefix", "suffix"):
            words = [w for p, s, w in target if (p, s) == (name, side)]
            if not words:
                sys.exit("Empty group. Check the seed.")
            print(name, side, len(words), words)

    print("Overlaps combined:", len(before) + len(additions) - len(target))
    if sys.argv[1:] != ["--apply"]:
        db.rollback()
        print("Preview only.")
        return

    for pool, side, word, weight in before:
        dest = classify(pool, side, word)
        if dest == pool:
            continue
        key = (ids[dest], side, word)
        old = (ids[pool], side, word)
        where = " WHERE pool_id=? AND type=? AND word=?"
        if db.execute("SELECT id FROM vocabulary" + where, key).fetchone():
            db.execute("UPDATE vocabulary SET weight=weight+?" + where, (weight, *key))
            db.execute("DELETE FROM vocabulary" + where, old)
        else:
            db.execute("UPDATE vocabulary SET pool_id=?" + where, (ids[dest], *old))

    for word in additions:
        db.execute("INSERT INTO vocabulary(pool_id,type,word,weight) VALUES (?, 'prefix', ?, 1)",
                   (ids["community"], word))
    if {(p,s,w): n for p,s,w,n in read()} != dict(target):
        raise RuntimeError("Verification failed")
    db.execute("INSERT INTO vocabulary_seeds(name) VALUES ('community_v2')")
    db.commit()
    print("Saved and verified.")


if not database.DB_PATH.is_file():
    sys.exit("Database missing.")
with closing(database.connect()) as db:
    if sys.argv[1:] == ["--apply"]:
        backup = database.DB_PATH.with_suffix(datetime.now().strftime(".%Y%m%d-%H%M%S-%f.bak"))
        with closing(sqlite3.connect(backup)) as copy:
            db.backup(copy)
        print("Backup", backup)
    run(db)
