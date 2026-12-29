from contextlib import closing

import database
import vocabulary

WORDS = {
    "classic": {
        "prefix": {
            'Water': 4, 'Would': 3, 'Ween': 4, 'Wonder': 5, 'Wintre': 2,
            'Wider': 2, 'Welcome': 3, 'Wheat': 2, 'Wall': 6, 'Wea': 40,
            'Wet': 2, 'Warp': 2, 'Whisp': 2, 'Wont': 1, 'Waffle': 2,
            'Warden': 2, 'War': 2, 'Whirl': 3, 'Whale': 2, 'Whisk': 2,
            'Wrench': 2, 'Wick': 2, 'Waddle': 2, 'Wyrm': 2, 'Wallow': 4,
            'Wisp': 4, 'Wart': 1, 'Waver': 2, 'Whack': 4, 'Whine': 2,
            'Whomp': 2, 'Wizzle': 2, 'Wicked': 2, 'Wumble': 2, 'Winkle': 2,
            'Western': 2, 'Wobble': 2, 'White': 6, 'Weald': 32, 'Weave': 2,
            'Weaver': 2, 'Weary': 2, 'Weaken': 3, 'Weapon': 5, 'Wealth': 2,
            'Weird': 2, 'Wee': 3, 'Wack': 2, 'Wade': 2, 'Wadi': 1,
            'Wads': 1, 'Wady': 1, 'Waff': 1, 'Waft': 1, 'Wage': 2,
            'Wags': 1, 'Waif': 1, 'Wail': 2, 'Wain': 1, 'Wait': 2,
            'Waka': 1, 'Wake': 2, 'Wale': 1, 'Wali': 1, 'Walk': 2,
            'Wame': 1, 'Wo': 1, 'What': 2, 'Whatt': 1, 'Wand': 2,
            'Wane': 1, 'Wans': 1, 'Want': 4, 'Wany': 1, 'Waqf': 1,
            'Warb': 1, 'Ward': 2, 'Ware': 2, 'Wark': 1, 'Worble': 1,
            'Wurble': 1, 'Wubble': 1, 'Wunky': 1, 'Wunder': 1, 'Wibble': 1,
            'Wiggly': 1, 'Wobulus': 1, 'Why': 2, 'Win': 2, 'Wombat': 1,
            'Wolf': 3, 'Wein': 3, 'Wurm': 2, 'Wiss': 1, 'Watt': 5,
            'Whom': 2, 'Wöt': 1, 'Weapart': 1, 'Woose': 2, 'Wa': 2,
            'The Wea': 3,
        },
        "suffix": {
            'pan': 4, 'pat': 7, 'pop': 4, 'port': 6, 'palm': 2,
            'bap': 1, 'part': 40, 'clank': 3, 'crank': 3, 'flap': 2,
            'plunk': 2, 'splat': 4, 'bark': 2, 'brank': 2, 'brink': 2,
            'brunt': 2, 'wea': 5, 'lot': 3, 'plank': 2, 'plonk': 3,
            'paint': 1, 'mat': 1, 'spat': 1, 'tack': 1, 'pant': 2,
            'pot': 2, 'pleen': 2, 'plea': 2, 'plat': 2, 'perry': 1,
            'pearl': 1, 'punch': 2, 'pad': 2, 'pet': 5, 'past': 2,
            'pam': 2, 'am': 2, 'horn': 1, 'corn': 2, 'flump': 2,
            'punk': 1, 'pert': 2, 'vert': 1, 'nant': 2,
        },
    },
    "meme": {
        "prefix": {
            'Blaze': 1, 'Crack': 1, 'Dread': 1, 'Frost': 1, 'Grave': 1,
            'Hollow': 1, 'Iron': 1, 'Jolly': 1, 'Knock': 1, 'Lumen': 1,
            'Wii': 3, 'Waldo': 2, 'Womped': 1, 'Walter': 2, 'Part': 1,
            'Pirate': 2, 'Fake': 2, 'Kelp': 2, 'Cat': 4, 'Lousy': 1,
            'Nosy': 1, 'Walpurgis': 1, 'Volt': 2, 'Dum': 1, 'Mute': 2,
            'Yay': 1, 'Ideal': 1, 'Unit-': 1, 'OC': 1, 'Fun': 2,
            'Kit': 1, 'Molt': 1, 'Moth': 2, 'Tilt': 1, 'Shop': 1,
            'Doll': 7, 'Langen': 1, 'Art': 2, 'Lesbian': 1, 'Crime': 3,
            'Crazy': 2, 'Role': 2, 'Red': 2, 'Blue': 5, 'Blau': 3,
            'Lawyer': 1, 'Great': 1, 'Gay': 2, 'Dog': 2, 'A': 1,
            'Kold': 2, 'Back': 1, 'Loopy': 2, 'Toon': 1, 'Soul': 1,
            'Demon': 1, 'Pilow': 1, 'Cold': 1, 'Uma': 1, 'Pretty': 1,
            'Kilo': 1, 'Shiver': 1, 'Cute': 2, 'Boy': 1, 'Suf': 1,
            'Sulfur': 2, 'Aurum': 1, 'Cuprum': 1, 'Argent': 1, 'Lune': 1,
            'Gun': 2, 'Dr. ': 2, 'Depp': 2, 'Fool': 1, 'Jest': 1,
            'Pen': 1, 'Per': 1, 'Cringe': 4, 'Clown': 6, 'Honk': 4,
            'Womp': 4, 'OwO': 4, 'Nerd': 3, 'Goober': 2, 'Smol': 2,
        },
        "suffix": {
            'mage': 5, 'coat': 2, 'snap': 3, 'whack': 3, 'blast': 2,
            'bloom': 2, 'spark': 3, 'snort': 2, 'whirl': 2, 'chunk': 2,
            'drift': 2, 'slam': 2, 'snack': 2, 'whist': 2, 'crash': 3,
            'bloop': 3, 'snip': 2, 'fling': 2, 'glorp': 2, 'smack': 3,
            'thump': 3, 'clash': 3, 'whomp': 3, 'blink': 2, 'plume': 2,
            'snarl': 2, 'twang': 2, 'clink': 2, 'flop': 2, 'zap': 2,
            'crack': 3, 'snout': 2, 'brisk': 2, 'chomp': 3, 'chonk': 2,
            'clunk': 3, 'clatter': 2, 'crunch': 3, 'crisp': 2, 'drip': 2,
            'drop': 2, 'flank': 2, 'flunk': 2, 'glint': 2, 'glomp': 2,
            'chump': 2, 'tink': 2, 'click': 2, 'glitch': 2, 'grand': 2,
            'grump': 3, 'smelt': 2, 'friend': 1, 'goo': 1, 'maiden': 1,
            'herald': 1, 'elf': 1, 'bold': 1, 'bolt': 1, 'kopf': 2,
            'cat': 2, 'meow': 1, 'gasp': 1, 'poll': 2, 'wish': 1,
            'fur': 5, 'doll': 1, 'bun': 2, 'bunny': 2, 'loot': 2,
            'song': 2, 'tale': 2, 'tail': 2, 'six': 1, 'seven': 2,
            'spin': 2, 'torn': 1, 'right': 1, 'stinky': 4, 'stuff': 1,
            'iron': 4, 'nine': 2, 'gtx': 1, 'fork': 2, 'avi': 1,
            'kronk': 1, 'tour': 1, 'day': 4, 'muted': 2, 'coin': 2,
            'silent': 1, 'osty': 1, 'kate': 1, 'goose': 2, 'ded': 1,
            'rip': 2, 'heart': 2, 'good': 2, 'bad': 3, 'pretty': 2,
            'soul': 2, 'demon': 2, 'ghost': 2, 'bie': 1, 'coffee': 2,
            'boba': 2, 'tea': 2, 'gate': 2, 'blind': 1, 'eyes': 1,
            'egg': 3, 'silly': 1, 'bat': 2, 'reff': 2, 'est': 1,
            'a': 1, 'safe': 1, 'rey': 2, 'bus': 1, 'lol': 1,
            'research': 1, 'deep': 2, '-san': 1, 'see': 1, 'sea': 1,
            'howl': 1, 'hungry': 1, 'sec': 2, 'daft': 1, 'lord': 4,
            'part': 8, 'clown': 3, 'bonk': 5, 'boop': 4, 'goober': 2,
            'pat': 2,
        },
    },
    "canto10": {
        "prefix": {
            'Pwie': 5, 'Wet': 5, 'Grand': 5,
        },
        "suffix": {
            'part': 5, 'noire': 5, 'pad': 5,
        },
    },
    "sinners": {
        "prefix": {
            'Wea': 12, 'Yi': 3, 'Faust': 3, 'Don': 3, 'Ryo': 3,
            'Meur': 3, 'Hong': 3, 'Heath': 3, 'Ish': 3, 'Rod': 3,
            'Sin': 3, 'Outis': 3, 'Greg': 3, 'Dante': 2, 'Verg': 2,
            'Charon': 2, 'Ideal': 2,
        },
        "suffix": {
            'part': 12, 'sang': 3, 'faust': 3, 'quixote': 3, 'shu': 3,
            'sault': 3, 'lu': 3, 'cliff': 3, 'mael': 3, 'dion': 3,
            'clair': 3, 'outis': 3, 'gor': 3, 'dante': 2, 'gilius': 2,
            'charon': 2,
        },
    },
    "factions": {
        "prefix": {
            'Wea': 12, 'Liu': 3, 'Zwei': 3, 'Cinq': 3, 'Seven': 3,
            'Shi': 3, 'Hana': 2, 'Oufi': 2, 'W': 3, 'R': 3,
            'N': 3, 'K': 3, 'T': 3, 'Blade': 3, 'Kuro': 3,
            'Middle': 3, 'Ring': 3, 'Index': 3, 'Thumb': 2, 'Dieci': 3,
            'Yuro': 2, 'Heishou': 2, 'Lobotomy': 2,
        },
        "suffix": {
            'part': 12, 'corp': 6, 'fixer': 4, 'association': 2, 'section': 2,
            'squad': 2, 'lineage': 3, 'kumo': 3, 'sister': 3, 'brother': 3,
            'finger': 2, 'proxy': 2, 'prescript': 3, 'urodivy': 2, 'pack': 3,
            'agent': 2,
        },
    },
    "ego": {
        "prefix": {
            'Wea': 12, 'Solemn': 3, 'Butter': 3, 'Red': 3, 'Blind': 3,
            'Fluid': 3, 'Rime': 3, 'Sun': 3, 'Heaven': 3, 'Fell': 3,
            'Ardor': 2, 'Tele': 2, 'Dimension': 2, 'Lantern': 2, 'Wing': 2,
            'Magic': 2, 'Funeral': 2, 'Regret': 2, 'Effervescent': 2,
        },
        "suffix": {
            'part': 12, 'lament': 3, 'fly': 3, 'eyes': 3, 'obsession': 3,
            'sac': 3, 'shank': 3, 'shower': 3, 'crack': 3, 'bullet': 3,
            'blossom': 2, 'pole': 2, 'shredder': 2, 'lantern': 2, 'beat': 2,
            'ego': 3, 'corrosion': 2, 'awakening': 2, 'soda': 2,
        },
    },
    "statuses": {
        "prefix": {
            'Wea': 12, 'Burn': 3, 'Bleed': 3, 'Tremor': 3, 'Rupture': 3,
            'Sink': 3, 'Poise': 3, 'Charge': 3, 'Wrath': 2, 'Lust': 2,
            'Sloth': 2, 'Glutton': 2, 'Gloom': 2, 'Pride': 2, 'Envy': 2,
            'Stagger': 2, 'Clash': 2, 'Coin': 2, 'Sanity': 2, 'Lunacy': 2,
        },
        "suffix": {
            'part': 12, 'burn': 3, 'bleed': 3, 'tremor': 3, 'rupture': 3,
            'sinking': 3, 'poise': 3, 'charge': 3, 'burst': 3, 'deluge': 3,
            'count': 2, 'potency': 2, 'fragile': 2, 'stagger': 2, 'coin': 2,
            'clash': 2, 'resonance': 2, 'lunacy': 2, 'enkephalin': 2, 'bough': 2,
        },
    },
    "lewd": {
        "prefix": {
            'Wench': 4, 'Boob': 1, 'Wank': 1, 'Hard': 2, 'Wiener': 1,
            'Wanker': 1, 'Fuck': 1, 'Kink': 2, 'Drool': 2, 'Insert': 1,
            'Horndog': 1, 'Horny': 4, 'Hung': 1, 'PP': 1, 'Lick': 1,
            'Fucked': 1, 'WTF': 1, 'Lewd': 1, 'Thirst': 1, 'Lust': 1,
            'Cum': 1, 'Cock': 1, 'Slut': 1, 'Spank': 1, 'Nipple': 1,
            'Bimbo': 1, 'Bulge': 1, 'Moan': 1, 'Tease': 1,
        },
        "suffix": {
            'plap': 4, 'clop': 2, 'grind': 3, 'smash': 4, 'ass': 3,
            'top': 1, 'sub': 1, 'pussy': 1, 'dick': 5, 'subby': 1,
            'kink': 2, 'butt': 1, 'scheidt': 1, 'knot': 2, 'toy': 4,
            'fuck': 2, 'job': 2, 'yiff': 1, 'slut': 1, 'dom': 2,
            'jack': 1, 'pee': 1, 'arse': 1, 'nis': 1, 'cum': 1,
            'cock': 1, 'lust': 1, 'moan': 1, 'spank': 1, 'tease': 1,
            'nipple': 1, 'bimbo': 1, 'bulge': 1, 'thirst': 1, 'lewd': 1,
            'dildo': 1,
        },
    },
    "community": {
        "prefix": {
            'Wuffle': 2, 'Weasel': 4, 'Fell': 4, 'Wal': 1, 'Drone': 2,
            'Leon': 2, 'Wuffl': 1, 'Fenri': 1, 'Alice': 1, 'Puppy': 1,
            'Walmart': 1,
        },
        "suffix": {
            'mart': 4, 'wuffle': 2, 'fell': 1, 'alice': 1, 'wuff': 3,
            'puppy': 1, 'drone': 1, 'leon': 2, 'pupper': 1, 'bot': 11,
            'sel': 4,
        },
    },
}


def seed():
    database.initialize()
    with closing(database.connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT 1 FROM vocabulary LIMIT 1").fetchone():
            return False
        for name, sides in WORDS.items():
            db.execute("INSERT INTO pools(name, scale) VALUES (?, ?) ON CONFLICT DO NOTHING",
                       (name, vocabulary.DEFAULT_POOLS[name]))
            pool_id = vocabulary.get_pool_id(db, name)
            for side, words in sides.items():
                db.executemany(
                    "INSERT INTO vocabulary(pool_id, type, word, weight) VALUES (?,?,?,?)",
                    ((pool_id, side, word, weight) for word, weight in words.items()),
                )
    return True


if __name__ == "__main__":
    print("Vocabulary loaded." if seed() else "Keeping existing vocabulary.")
