import random

FILES = (
    "36877f9480fb.png",
    "58d9043f7619.png",
    "885b7e2a4ad3.webp",
    "2f35f4eec537.png",
    "a135a2d69fb0.png",
    "72c1e3bd9fa0.png",
    "2a12140bb659.png",
    "e61d2dc79113.png",
)


def weights(pre, suf):
    return [
        10, 10, 10, 10, 10,
        50 if suf == "mart" else 2,
        50 if pre == "Drone" or suf == "bot" else 2,
        100 if (pre, suf) == ("Wea", "sel") else 1,
    ]


def pick(pre, suf):
    file = random.choices(FILES, weights=weights(pre, suf))[0]
    return f"https://cdn.imgchest.com/files/{file}"
