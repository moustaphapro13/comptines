"""Mois de quiz « Ding & Dang Quiz » pour la chaîne anglaise (3 déc. 2026 – 2 janv. 2027).
python3 -m quiz.build quiz.month e01 render     (épisodes longs e01..e13)
python3 -m quiz.build quiz.month s01 render     (Shorts s01..s31)"""
import datetime, random
from .content import *
from .art import CAT

# ------------------------------------------------------------------ fabrique de niveaux
def mk(rnd, plan, used):
    out = []
    for p in plan:
        kind, n = p[0], p[-1]
        for _ in range(n):
            out.append(one(rnd, kind, p, used))
    rnd.shuffle(out)
    return out


def pick(rnd, pool, used, tag):
    free = [k for k in pool if (tag, k) not in used]
    if not free:
        free = list(pool)
    k = rnd.choice(free); used.add((tag, k))
    return k


def one(rnd, kind, p, used):
    if kind == "shadow":
        return shadow(rnd, pick(rnd, p[1], used, "show"))
    if kind == "peek":
        return peek(rnd, pick(rnd, [k for k in p[1] if k in PEEK], used, "show"))
    if kind == "sound":
        k = pick(rnd, sounding(p[1]), used, "sound")
        return snd(rnd, k, sounding(p[2] if len(p) > 3 else p[1]))
    if kind == "count":
        k = pick(rnd, p[1], used, "count")
        lo, hi = p[2]
        return count(rnd, k, rnd.randint(lo, hi))
    if kind == "odd":
        group, others = p[1], p[2]
        o = pick(rnd, others, used, "odd")
        return odd(rnd, [g for g in group if g != o], o, same=p[3] if len(p) > 4 else False)
    if kind == "color":
        k = pick(rnd, p[1], used, "color")
        tgt = pick(rnd, ["red", "blue", "yellow", "green", "orange", "purple", "pink"], used, "col")
        return color(rnd, k, tgt)
    if kind == "shape":
        tgt = pick(rnd, p[1] if len(p) > 2 else SHAPES, used, "shape")
        return shape_r(rnd, tgt, 3 if rnd.random() < 0.4 else 4)
    if kind == "big":
        k = pick(rnd, p[1], used, "big")
        return bigsmall(rnd, k, rnd.choice(["biggest", "smallest"]))
    if kind == "fact":
        i = pick(rnd, p[1], used, "fact")
        return fact(rnd, i)
    raise ValueError(kind)


ANIM = FARM + WILD
EVERY = FARM + WILD + SEA + BUGS + FRUIT + VEH + TOYS + XMAS
F = lambda *keys: facts_with(keys)

# ------------------------------------------------------------------ épisodes longs
EPS = [
    dict(date="2026-12-04", title="Guess the\nFarm Animals!", t="Guess the Farm Animals!", emoji="🐮", theme="farm",
         topic="let's guess the farm animals", show=["cow", "pig", "duck", "sheep"],
         levels=[[("shadow", FARM, 4), ("sound", FARM, 4), ("count", FARM, (1, 4), 3)],
                 [("peek", FARM, 3), ("odd", FARM, VEH + FRUIT, 3), ("count", FARM, (4, 7), 2), ("fact", F("cow", "chicken", "rabbit"), 3)],
                 [("shadow", FARM, 3), ("sound", FARM, 3), ("count", FARM, (7, 10), 2), ("odd", FARM, FARM, True, 3)]],
         learn=["animal shadows", "animal sounds", "counting", "finding the odd one out"]),
    dict(date="2026-12-07", title="Let's Count\nto 10!", t="Let's Count to 10!", emoji="🔢", theme="garden",
         topic="let's count from one to ten", show=["apple", "duck", "star", "balloon"],
         levels=[[("count", FRUIT + FARM, (1, 3), 7), ("big", FRUIT + FARM, 4)],
                 [("count", TOYS + BUGS + VEH, (4, 6), 7), ("big", TOYS + WILD, 4)],
                 [("count", EVERY, (7, 10), 8), ("odd", FRUIT, TOYS, True, 3)]],
         learn=["counting from 1 to 10", "big and small", "numbers"]),
    dict(date="2026-12-09", title="Colors\nQuiz!", t="Colors Quiz! Find the Right Color", emoji="🌈", theme="party",
         topic="let's play with colors", show=["balloon", "rainbow", "ball", "heart"],
         levels=[[("color", ["balloon", "ball", "star", "heart"], 7), ("fact", F("banana", "strawberry"), 4)],
                 [("color", ["car", "kite", "umbrella", "fish", "gift"], 6), ("fact", F("frog", "grapes", "orange"), 5)],
                 [("color", ["mitten", "apple", "bell", "butterfly", "flower"], 7), ("odd", FRUIT, VEH, 4)]],
         learn=["colors: red, blue, yellow, green, orange, purple and pink", "matching colors to things"]),
    dict(date="2026-12-11", title="Guess the\nWild Animals!", t="Guess the Wild Animals!", emoji="🦁", theme="wild",
         topic="let's guess the wild animals", show=["lion", "elephant", "giraffe", "monkey"],
         levels=[[("shadow", WILD, 4), ("sound", WILD, ANIM, 4), ("count", WILD, (1, 4), 3)],
                 [("peek", WILD, 4), ("fact", F("giraffe", "elephant", "zebra", "monkey"), 4), ("odd", WILD, VEH + FRUIT, 3)],
                 [("shadow", WILD, 3), ("sound", WILD, ANIM, 3), ("count", WILD, (6, 10), 2), ("fact", F("penguin", "owl"), 2), ("big", WILD, 1)]],
         learn=["wild animal names", "animal sounds", "animal shadows", "fun animal facts"]),
    dict(date="2026-12-14", title="Things\nThat Go!", t="Things That Go! Guess the Vehicle", emoji="🚒", theme="road",
         topic="let's guess things that go", show=["car", "train", "firetruck", "plane"],
         levels=[[("shadow", VEH, 4), ("sound", VEH, 4), ("count", VEH, (1, 4), 3)],
                 [("fact", F("rocket", "firetruck", "train", "boat", "tractor"), 5), ("color", ["car"], 2), ("odd", VEH, FARM + FRUIT, 4)],
                 [("shadow", VEH, 4), ("count", VEH, (6, 10), 3), ("big", VEH, 2), ("fact", F("plane", "snail"), 2)]],
         learn=["vehicle names", "vehicle sounds", "counting cars, buses and trains"]),
    dict(date="2026-12-16", title="Sea Animals\n& Little Bugs!", t="Sea Animals & Little Bugs Quiz", emoji="🐙", theme="sea",
         topic="let's dive under the sea and meet little bugs", show=["fish", "octopus", "whale", "bee"],
         levels=[[("shadow", SEA + BUGS, 5), ("count", ["fish", "bee", "ladybug", "snail"], (1, 4), 3), ("color", ["fish", "butterfly"], 3)],
                 [("peek", SEA + BUGS, 4), ("fact", F("fish", "octopus", "bee", "snail"), 4), ("odd", SEA, FARM + VEH, 3)],
                 [("shadow", SEA + BUGS, 4), ("count", SEA + BUGS, (6, 10), 3), ("sound", ["bee", "fish", "frog", "snake"], ANIM, 2), ("big", SEA, 2)]],
         learn=["sea animals", "bugs and insects", "counting", "colors"]),
    dict(date="2026-12-18", title="Christmas\nQuiz!", t="Christmas Quiz for Kids", emoji="🎄", theme="xmas",
         topic="it's a Christmas quiz", show=["xmastree", "gift", "snowman", "reindeer"],
         levels=[[("shadow", XMAS, 4), ("count", ["gift", "bell", "star", "snowflake"], (1, 4), 4), ("color", ["gift", "mitten"], 3)],
                 [("peek", ["snowman", "reindeer", "penguin", "owl"], 3), ("fact", F("star", "reindeer", "bell", "mitten"), 4), ("odd", XMAS, FARM + FRUIT, 4)],
                 [("shadow", XMAS, 4), ("count", XMAS, (6, 10), 3), ("big", ["snowman", "xmastree", "gift"], 2), ("color", ["bell", "star"], 2)]],
         learn=["Christmas words", "counting presents and stars", "colors", "shadows"]),
    dict(date="2026-12-21", title="Yummy\nFruit Quiz!", t="Yummy Fruit Quiz", emoji="🍓", theme="garden",
         topic="let's guess the yummy fruits", show=["strawberry", "banana", "apple", "grapes"],
         levels=[[("shadow", FRUIT, 4), ("count", FRUIT, (1, 4), 4), ("fact", F("banana", "apple"), 3)],
                 [("peek", ["rabbit", "monkey", "bear", "mouse"], 2), ("odd", FRUIT, VEH + TOYS, 4), ("count", FRUIT + TREATS, (4, 7), 3), ("fact", F("rabbit", "monkey"), 2)],
                 [("shadow", FRUIT + TREATS, 4), ("count", FRUIT, (7, 10), 3), ("big", FRUIT, 2), ("fact", F("grapes", "orange", "pear"), 2)]],
         learn=["fruit names", "colors of fruits", "counting", "healthy food"]),
    dict(date="2026-12-23", title="Shapes\nQuiz!", t="Shapes Quiz! Circle, Square, Triangle", emoji="🔺", theme="party",
         topic="let's find the shapes", show=["shape:circle", "shape:square", "shape:triangle", "shape:star"],
         levels=[[("shape", ["circle", "square", "triangle", "star", "heart"], 8), ("count", ["star", "heart", "balloon"], (1, 4), 3)],
                 [("shape", SHAPES, 8), ("odd", TOYS, FRUIT, True, 3)],
                 [("shape", ["rectangle", "oval", "diamond", "triangle", "circle", "square"], 7), ("count", ["star", "heart"], (6, 10), 2), ("big", ["star", "heart", "ball"], 2)]],
         learn=["shapes: circle, square, triangle, rectangle, oval, diamond, heart and star", "counting"]),
    dict(date="2026-12-25", title="Merry Christmas\nMega Quiz!", t="Merry Christmas Mega Quiz", emoji="🎁", theme="xmas",
         topic="it's Christmas! Let's play a mega quiz", show=["gift", "gingerbread", "bell", "candycane"],
         levels=[[("shadow", XMAS, 4), ("color", ["gift", "bell", "mitten", "star"], 4), ("count", XMAS, (1, 5), 3)],
                 [("peek", ["reindeer", "snowman", "penguin", "owl", "bear"], 4), ("fact", F("star", "reindeer", "bell", "mitten", "snowman"), 4), ("odd", XMAS, WILD + VEH, 3)],
                 [("shadow", XMAS + ["penguin", "owl"], 4), ("count", XMAS, (6, 10), 3), ("big", XMAS, 2), ("odd", XMAS, XMAS, True, 2)]],
         learn=["Christmas words", "colors", "counting", "shadows"]),
    dict(date="2026-12-28", title="Peekaboo!\nWho's Hiding?", t="Peekaboo! Who's Hiding? Animal Quiz", emoji="👀", theme="farm",
         topic="some animals are hiding! Let's find them", show=["rabbit", "owl", "frog", "bear"],
         levels=[[("peek", FARM, 6), ("sound", FARM + WILD, 5)],
                 [("peek", WILD, 6), ("shadow", ANIM, 5)],
                 [("peek", ANIM + SEA, 6), ("fact", F("owl", "frog", "rabbit", "snail"), 3), ("count", ANIM, (5, 9), 2)]],
         learn=["animal names", "observation", "animal sounds", "shadows"]),
    dict(date="2026-12-30", title="Big or\nSmall?", t="Big or Small? Smart Kids Quiz", emoji="🐘", theme="garden",
         topic="big or small? Let's find out", show=["elephant", "mouse", "whale", "ladybug"],
         levels=[[("big", ANIM + FRUIT, 6), ("count", ANIM, (1, 4), 3), ("color", ["ball", "balloon"], 2)],
                 [("big", VEH + TOYS + SEA, 5), ("fact", F("snail", "rocket", "giraffe", "elephant"), 4), ("odd", ANIM, VEH, 2)],
                 [("big", EVERY, 5), ("fact", F("penguin", "owl", "fish", "bee"), 3), ("count", EVERY, (7, 10), 3)]],
         learn=["big and small", "fast and slow", "fun facts", "counting"]),
    dict(date="2027-01-01", title="Happy New Year\nSuper Quiz!", t="Happy New Year Super Quiz", emoji="🎉", theme="party",
         topic="happy New Year! It's a super quiz with everything", show=["star", "balloon", "cupcake", "rocket"],
         levels=[[("shadow", EVERY, 4), ("sound", FARM + WILD + VEH, 4), ("color", ["balloon", "star", "ball"], 3)],
                 [("peek", ANIM, 3), ("count", EVERY, (4, 7), 3), ("shape", SHAPES, 2), ("fact", list(range(len(FACTS))), 3)],
                 [("shadow", EVERY, 3), ("odd", FRUIT, VEH + ANIM, 2), ("count", EVERY, (7, 10), 2), ("fact", list(range(len(FACTS))), 2), ("big", EVERY, 2)]],
         learn=["animals", "colors", "shapes", "counting", "sounds", "fun facts"]),
]

# ------------------------------------------------------------------ Shorts (3 manches)
SH = [  # titre, émoji, thème, recette
    ("Guess the Shadow!", "🐷", "farm", [("shadow", FARM, 3)]),
    ("Who Says Moo?", "🐮", "farm", [("sound", FARM, 3)]),
    ("Can You Count the Ducks?", "🦆", "garden", [("count", ["duck", "chick", "pig"], (3, 8), 3)]),
    ("Find the Right Color!", "🎈", "party", [("color", ["balloon", "ball", "star"], 3)]),
    ("Peekaboo! Who Is Hiding?", "👀", "farm", [("peek", FARM, 3)]),
    ("Count with Me!", "⭐", "garden", [("count", ["star", "apple", "balloon", "ladybug"], (2, 9), 3)]),
    ("Which One Is Different?", "🤔", "party", [("odd", FRUIT, VEH, 3)]),
    ("Guess the Wild Animal!", "🦁", "wild", [("shadow", WILD, 3)]),
    ("Who Says Roar?", "🐯", "wild", [("sound", WILD, ANIM, 3)]),
    ("Animal Fun Facts!", "🦒", "wild", [("fact", F("giraffe", "elephant", "monkey", "zebra"), 3)]),
    ("Guess the Vehicle!", "🚗", "road", [("shadow", VEH, 3)]),
    ("Beep Beep! What Goes There?", "🚌", "road", [("sound", VEH, 3)]),
    ("Count the Cars!", "🚙", "road", [("count", VEH, (3, 9), 3)]),
    ("Under the Sea Quiz!", "🐠", "sea", [("shadow", SEA, 2), ("count", ["fish"], (4, 8), 1)]),
    ("Little Bugs Quiz!", "🐞", "garden", [("peek", BUGS + ["frog"], 2), ("fact", F("bee", "snail"), 1)]),
    ("Christmas Shadows!", "🎄", "xmas", [("shadow", XMAS, 3)]),
    ("Count the Presents!", "🎁", "xmas", [("count", ["gift", "bell", "candycane"], (3, 9), 3)]),
    ("Christmas Colors!", "🔔", "xmas", [("color", ["gift", "bell", "mitten"], 3)]),
    ("Yummy Fruit Shadows!", "🍌", "garden", [("shadow", FRUIT, 3)]),
    ("Count the Strawberries!", "🍓", "garden", [("count", ["strawberry", "cherries", "orange"], (3, 9), 3)]),
    ("Find the Shape!", "🔺", "party", [("shape", SHAPES, 3)]),
    ("Who Pulls Santa's Sleigh?", "🦌", "xmas", [("fact", F("reindeer", "star", "bell"), 3)]),
    ("Christmas Eve Quiz!", "🌟", "xmas", [("peek", ["snowman", "reindeer", "penguin"], 1), ("count", ["star"], (5, 9), 1), ("shadow", XMAS, 1)]),
    ("Merry Christmas Quiz!", "🎅", "xmas", [("shadow", XMAS, 1), ("color", ["gift"], 1), ("odd", XMAS, FRUIT, 1)]),
    ("Big or Small?", "🐘", "garden", [("big", ANIM, 3)]),
    ("Who Is Hiding in the Forest?", "🦉", "wild", [("peek", ["owl", "bear", "monkey", "frog", "snake"], 3)]),
    ("Farm Animal Sounds!", "🐴", "farm", [("sound", FARM, 3)]),
    ("Smart Animal Quiz!", "🦋", "garden", [("fact", F("owl", "fish", "frog", "bee"), 3)]),
    ("Count to Ten!", "🔟", "party", [("count", EVERY, (8, 10), 3)]),
    ("New Year's Eve Quiz!", "🎉", "party", [("shadow", EVERY, 1), ("color", ["balloon"], 1), ("count", ["star"], (6, 10), 1)]),
    ("Happy New Year Quiz!", "🎆", "party", [("sound", ANIM, 1), ("shape", SHAPES, 1), ("peek", ANIM, 1)]),
]
HOOKS = ["Can you get all three?", "Three questions! Ready? Go!", "Let's play! Can you guess them all?", "Quick quiz time! Ready?"]

ROOT = "out/en/quiz/"


def _showkeys(show):
    return show


def long_spec(i):
    e = EPS[i]
    rnd = random.Random(100 + i); used = set()
    levels = [mk(rnd, plan, used) for plan in e["levels"]]
    nxt = EPS[i + 1]["t"].split("!")[0].split("?")[0] if i + 1 < len(EPS) else None
    sp = episode(e["title"], e["theme"], e["topic"], [], levels, next_topic=None)
    sp["showcase"] = [k for k in e["show"] if not k.startswith("shape:")]
    return sp


def short_spec(i):
    title, emo, theme, recipe = SH[i]
    rnd = random.Random(500 + i); used = set()
    rounds = mk(rnd, recipe, used)
    return short(title.replace(" ", "\n", 1) if len(title) > 14 else title, theme, HOOKS[i % len(HOOKS)], rounds)


def get(ident):
    if ident.startswith("e"):
        i = int(ident[1:]) - 1
        return long_spec(i), "long", f"{ROOT}e{i + 1:02d}/quiz-e{i + 1:02d}.mp4"
    i = int(ident[1:]) - 1
    return short_spec(i), "short", f"{ROOT}s{i + 1:02d}/quiz-s{i + 1:02d}.mp4"


def short_date(i):
    return (datetime.date(2026, 12, 3) + datetime.timedelta(days=i)).isoformat()
