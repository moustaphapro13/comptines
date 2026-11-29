"""Fabrique des manches de quiz (textes anglais) et des épisodes complets."""
import random
from .art import CAT, COLORS, an
from .engine import NUMS

FARM = ["cow", "pig", "sheep", "horse", "chicken", "chick", "duck", "dog", "cat", "rabbit", "mouse"]
WILD = ["elephant", "lion", "giraffe", "monkey", "zebra", "bear", "crocodile", "snake", "owl", "penguin", "turtle", "frog"]
SEA = ["fish", "whale", "octopus", "turtle", "frog", "crocodile"]
BUGS = ["snail", "bee", "butterfly", "ladybug"]
FRUIT = ["apple", "banana", "strawberry", "pear", "cherries", "orange", "watermelon", "grapes"]
TREATS = ["icecream", "cupcake", "carrot"]
VEH = ["car", "bus", "train", "plane", "boat", "rocket", "firetruck", "tractor"]
TOYS = ["ball", "balloon", "kite", "umbrella", "teddy", "drum"]
SKY = ["sun", "moon", "star", "cloud", "rainbow"]
XMAS = ["gift", "xmastree", "snowman", "bell", "candycane", "stocking", "gingerbread", "snowflake", "santahat", "mitten", "reindeer"]
NATURE = ["flower", "tree", "house"]
GROUP_NAME = {"farm": "farm animals", "wild": "wild animals", "sea": "sea animals", "fruit": "fruits", "vehicle": "things that go",
              "toy": "toys", "xmas": "Christmas things", "bug": "little bugs", "sky": "things in the sky", "treat": "yummy treats"}
SHAPES = ["circle", "square", "triangle", "rectangle", "heart", "star", "oval", "diamond"]

name = lambda k: CAT[k][0]
plural = lambda k: CAT[k][1]
sound = lambda k: CAT[k][2]
cat = lambda k: CAT[k][3]


def sounding(pool):
    return [k for k in pool if sound(k)]


# ------------------------------------------------------------------ types de manches
def shadow(rnd, k):
    animal = cat(k) in ("farm", "wild", "sea", "bug")
    q = rnd.choice(["Whose shadow is this?", "Look at this shadow! Who is it?", "Hmm... whose shadow is that?"] if animal else
                   ["What is this shadow?", "Look at this shadow! What is it?", "Hmm... what could this shadow be?"])
    rev = rnd.choice(["It's {a}!", "Yes! It's {a}!", "You got it! {A}!"]).format(a=an(name(k)), A=an(name(k)).capitalize())
    if sound(k):
        rev += " " + sound(k)
    return dict(type="shadow", q=q, show="Whose shadow is this?" if animal else "What is this shadow?", opts=[dict(key=k)], ans=0,
                reveal=rev, word=name(k).upper())


PEEK = {"cow": (0.36, -0.15), "pig": (0.33, -0.08), "sheep": (0.3, -0.12), "horse": (0.33, -0.33), "chicken": (0.18, -0.22),
        "duck": (0.25, -0.24), "dog": (0.33, -0.2), "cat": (0.3, -0.25), "rabbit": (0.18, -0.3), "elephant": (0.32, -0.08),
        "lion": (0.25, -0.17), "giraffe": (0.2, -0.42), "monkey": (0.0, -0.15), "zebra": (0.3, -0.3), "bear": (0.33, -0.15),
        "crocodile": (0.35, -0.02), "owl": (0.0, -0.17), "penguin": (0.0, -0.22), "turtle": (0.0, -0.12), "frog": (0.0, -0.1),
        "fish": (-0.35, 0.0), "octopus": (0.0, -0.1), "snail": (-0.06, -0.02), "bee": (-0.05, 0.06), "mouse": (0.2, -0.1),
        "chick": (0.08, -0.17), "whale": (-0.38, 0.0), "reindeer": (0.33, -0.3), "snowman": (0.0, -0.25), "giraffe2": (0, 0)}


def peek(rnd, k):
    q = rnd.choice(["Peekaboo! Who is hiding?", "Someone is peeking! Who is it?", "Look closely! Who is hiding in there?"])
    rev = rnd.choice(["Peekaboo! It's {a}!", "Surprise! It's {a}!", "There you are, little {n}!"]).format(a=an(name(k)), n=name(k))
    if sound(k):
        rev += " " + sound(k)
    return dict(type="peek", q=q, show="Who is hiding?", opts=[dict(key=k)], ans=0, peek=PEEK.get(k, (0.15, -0.15)),
                reveal=rev, word=name(k).upper())


def snd(rnd, k, pool):
    others = rnd.sample([x for x in pool if x != k and sound(x) != sound(k)], 2)
    opts = [k] + others; rnd.shuffle(opts)
    s = sound(k)
    q = rnd.choice(["Listen! {s} Who says that?", "Who says {s}", "{s} Hmm... who makes that sound?"]).format(s=s)
    rev = rnd.choice(["The {n}! {s}", "It's the {n}! {s}", "Yes, the {n} says {s}"]).format(n=name(k), s=s)
    return dict(type="sound", q=q, show=f"Who says “{s.rstrip('!').split('!')[0].split(',')[0]}”?", opts=[dict(key=x) for x in opts],
                ans=opts.index(k), reveal=rev, word=name(k).upper())


def odd(rnd, group, other, same=False):
    """group : liste de clés de la même famille ; other : l'intrus."""
    if same:
        base = rnd.choice(group); items = [base] * 3
        why = f"The others are all {plural(base)}!"
    else:
        items = rnd.sample(group, 3)
        why = f"The others are all {GROUP_NAME.get(cat(items[0]), 'the same')}!"
    opts = items + [other]; rnd.shuffle(opts)
    q = rnd.choice(["Which one is different?", "One of these is not like the others! Which one?", "Find the odd one out!"])
    rev = f"The {name(other)}! " + why
    return dict(type="odd", q=q, show="Which one is different?", opts=[dict(key=x) for x in opts], ans=opts.index(other),
                reveal=rev, word=name(other).upper())


def count(rnd, k, n):
    q = rnd.choice(["How many {p} can you count?", "Let's count! How many {p}?", "Count the {p}! How many are there?"]).format(p=plural(k))
    rev = f"{NUMS[n]} {plural(k) if n > 1 else name(k)}! " + rnd.choice(["Well done!", "Great counting!", "Yay!", "Super!"])
    return dict(type="count", q=q, show=f"How many {plural(k)}?", opts=[dict(key=k)], n=n, ans=0, reveal=rev, word=str(n))


def color(rnd, k, target, others=None):
    pool = [c for c in ["red", "blue", "yellow", "green", "orange", "purple", "pink"] if c != target]
    others = others or rnd.sample(pool, 2 if rnd.random() < 0.5 else 3)
    cols = [target] + others; rnd.shuffle(cols)
    q = rnd.choice(["Can you find the {c} {n}?", "Where is the {c} {n}?", "Quick! Find the {c} {n}!"]).format(c=target, n=name(k))
    rev = rnd.choice(["{C}! Great job!", "That's the {c} one! Well done!", "Yes! {C}!"]).format(c=target, C=target.capitalize())
    return dict(type="color", q=q, show=f"Find the {target.upper()} {name(k)}!", opts=[dict(key=k, col=COLORS[c]) for c in cols],
                ans=cols.index(target), reveal=rev, word=target.upper(), wcol=COLORS[target] if target != "yellow" else "#FFD93B")


def shape_r(rnd, target, n=4):
    others = rnd.sample([s for s in SHAPES if s != target], n - 1)
    kinds = [target] + others; rnd.shuffle(kinds)
    cols = rnd.sample(["#E8402A", "#3D8BEB", "#FFD93B", "#4CAF50", "#FF9A1F", "#8E5CC2", "#FF6FA8"], n)
    q = rnd.choice(["Where is the {s}?", "Can you find the {s}?", "Point to the {s}!"]).format(s=target)
    rev = rnd.choice(["There it is! The {s}!", "Yes! That's the {s}!", "Good job! A {s}!"]).format(s=target)
    return dict(type="shape", q=q, show=f"Find the {target.upper()}!", opts=[dict(key="shape", shape=s, col=c) for s, c in zip(kinds, cols)],
                ans=kinds.index(target), reveal=rev, word=target.upper())


def bigsmall(rnd, k, which):
    sc = [1.0, 0.68, 0.42]; rnd.shuffle(sc)
    ans = sc.index(1.0 if which == "biggest" else 0.42)
    q = f"Which {name(k)} is the {which}?"
    rev = rnd.choice([f"This one! It's the {which}!", f"Yes! That {name(k)} is the {which}!"])
    return dict(type="big", q=q, show=f"Which one is the {which.upper()}?", opts=[dict(key=k, scale=s) for s in sc], ans=ans,
                reveal=rev, word=which.upper())


FACTS = [  # question, bannière, bonnes réponses, mauvaises, révélation
    ("Which one can fly?", "Which one can FLY?", ["owl", "bee", "butterfly", "plane", "ladybug"], ["pig", "cow", "elephant", "snail", "turtle", "car", "bus", "train", "teddy"], "The {n} can fly! Whee!"),
    ("Which one lives in the water?", "Who lives in the WATER?", ["fish", "whale", "octopus"], ["cow", "lion", "giraffe", "monkey", "car", "horse", "sheep"], "The {n}! Splash, splash!"),
    ("Which one is a fruit?", "Which one is a FRUIT?", FRUIT, ["car", "ball", "teddy", "drum", "kite", "bus", "boat"], "The {n}! Yummy!"),
    ("Which one gives us milk?", "Who gives us MILK?", ["cow"], ["pig", "duck", "dog", "chicken", "horse", "cat"], "The cow! Moo! Thank you for the milk!"),
    ("Which one lays eggs?", "Who lays EGGS?", ["chicken"], ["cow", "pig", "dog", "horse", "sheep", "cat"], "The hen! Cluck, cluck! An egg!"),
    ("Which one has a very long neck?", "Who has a LONG NECK?", ["giraffe"], ["lion", "elephant", "monkey", "bear", "pig", "zebra"], "The giraffe! What a long neck!"),
    ("Which one has a long trunk?", "Who has a TRUNK?", ["elephant"], ["lion", "giraffe", "monkey", "bear", "horse", "zebra"], "The elephant! Pawoo!"),
    ("Which one has stripes?", "Who has STRIPES?", ["zebra", "bee"], ["lion", "horse", "pig", "frog", "elephant", "sheep"], "The {n}! Look at those stripes!"),
    ("Which one loves bananas?", "Who loves BANANAS?", ["monkey"], ["cow", "penguin", "fish", "duck", "snail", "pig"], "The monkey! Ooh ooh, aah aah!"),
    ("Which one loves carrots?", "Who loves CARROTS?", ["rabbit"], ["lion", "fish", "owl", "snake", "penguin", "crocodile"], "The bunny! Munch, munch!"),
    ("Which one makes honey?", "Who makes HONEY?", ["bee"], ["butterfly", "ladybug", "snail", "frog", "duck", "owl"], "The bee! Buzz, buzz!"),
    ("Which one has eight arms?", "Who has EIGHT ARMS?", ["octopus"], ["fish", "whale", "turtle", "crab" if False else "frog", "snail"], "The octopus! Wiggle, wiggle!"),
    ("Which one carries a shell?", "Who has a SHELL?", ["snail", "turtle"], ["fish", "frog", "bee", "mouse", "duck", "lion"], "The {n}! Its shell is its house!"),
    ("Which one is the slowest?", "Which one is the SLOWEST?", ["snail", "turtle"], ["rocket", "plane", "car", "horse", "train"], "The {n}! Slowly, slowly..."),
    ("Which one goes to space?", "Which one goes to SPACE?", ["rocket"], ["bus", "car", "boat", "tractor", "train"], "The rocket! Three, two, one... Blast off!"),
    ("Which one puts out fires?", "Who puts out FIRES?", ["firetruck"], ["bus", "car", "tractor", "boat", "plane"], "The fire truck! Nee-naw, nee-naw!"),
    ("Which one goes on the rails?", "Which one goes on RAILS?", ["train"], ["car", "boat", "plane", "rocket", "bus"], "The train! Choo choo!"),
    ("Which one sails on the water?", "Which one goes on WATER?", ["boat"], ["car", "train", "bus", "tractor", "rocket"], "The boat! Toot toot!"),
    ("Which one works on the farm?", "Which one works on the FARM?", ["tractor"], ["rocket", "plane", "boat", "firetruck"], "The tractor! Putt putt putt!"),
    ("Which one shines at night?", "What shines at NIGHT?", ["moon"], ["sun", "rainbow", "cloud", "ball"], "The moon! Good night, moon!"),
    ("Which one is hot?", "Which one is HOT?", ["sun"], ["snowman", "snowflake", "moon", "icecream"], "The sun! It's so warm!"),
    ("Which one is cold?", "Which one is COLD?", ["snowman", "snowflake", "icecream"], ["sun", "cupcake", "teddy"], "The {n}! Brrr, so cold!"),
    ("Which one do we wear on our hands?", "What do we wear on our HANDS?", ["mitten"], ["santahat", "stocking", "ball", "gift"], "Mittens! Warm little hands!"),
    ("Which one do we put on top of the Christmas tree?", "What goes on TOP of the tree?", ["star"], ["candycane", "mitten", "gift", "snowman"], "The star! Twinkle, twinkle!"),
    ("Who pulls Santa's sleigh?", "Who pulls Santa's SLEIGH?", ["reindeer"], ["cow", "dog", "penguin", "sheep", "horse"], "The reindeer! Jingle, jingle!"),
    ("Which one rings ding dong?", "Which one goes DING DONG?", ["bell"], ["drum", "star", "gift", "candycane"], "The bell! Ding dong, ding dong!"),
    ("What can we play with in the wind?", "What flies in the WIND?", ["kite"], ["drum", "teddy", "ball", "cupcake"], "The kite! Up, up, up!"),
    ("What do we use in the rain?", "What do we use in the RAIN?", ["umbrella"], ["kite", "ball", "drum", "teddy"], "The umbrella! Pitter patter!"),
    ("Which one is yellow?", "Which one is YELLOW?", ["banana", "chick", "sun"], ["strawberry", "frog", "whale", "grapes", "pig"], "The {n}! Yellow, yellow!"),
    ("Which one is red?", "Which one is RED?", ["strawberry", "apple", "firetruck", "ladybug"], ["banana", "frog", "whale", "grapes", "pear"], "The {n}! Red, red, red!"),
    ("Which one is green?", "Which one is GREEN?", ["frog", "pear", "crocodile", "xmastree"], ["banana", "pig", "whale", "orange", "strawberry"], "The {n}! Green, green!"),
    ("Which one is purple?", "Which one is PURPLE?", ["grapes", "octopus"], ["banana", "frog", "pig", "orange", "apple"], "The {n}! Purple, purple!"),
    ("Which one is orange?", "Which one is ORANGE?", ["orange", "carrot"], ["frog", "whale", "grapes", "banana", "pig"], "The {n}! Orange, orange!"),
    ("Which one hops?", "Who can HOP?", ["rabbit", "frog"], ["snail", "fish", "snake", "turtle", "cow"], "The {n}! Hop, hop, hop!"),
    ("Which one lives where it's very cold?", "Who lives in the ICE?", ["penguin"], ["lion", "monkey", "giraffe", "crocodile", "zebra"], "The penguin! Waddle, waddle!"),
    ("Who says hoo hoo at night?", "Who is awake at NIGHT?", ["owl"], ["chicken", "duck", "bee", "butterfly"], "The owl! Hoo! Hoo!"),
]


def fact(rnd, i, n=3):
    q, show, good, bad, rev = FACTS[i]
    g = rnd.choice(good)
    b = rnd.sample([x for x in bad if x in CAT and x != g], n - 1)
    opts = [g] + b; rnd.shuffle(opts)
    return dict(type="pick", q=q, show=show, opts=[dict(key=x) for x in opts], ans=opts.index(g), reveal=rev.format(n=name(g)),
                word=name(g).upper())


def facts_with(keys):
    return [i for i, f in enumerate(FACTS) if any(k in keys for k in f[2])]


# ------------------------------------------------------------------ épisodes
LEVELS = [("LEVEL 1", "Easy peasy!", "Level one! Easy peasy!"),
          ("LEVEL 2", "A little trickier!", "Level two! It's getting a little trickier!"),
          ("LEVEL 3", "Super tricky!", "Level three! Super tricky! Are you ready?")]
LEVELS_SHORT = [("LEVEL 1", "", "")]


def episode(title, theme, topic, showcase, levels, bye="Great job!", next_topic=None):
    """levels : 3 listes de manches."""
    intro = [("ding", "Hi friends! I'm Ding!"), ("dang", "And I'm Dang! Welcome to the Ding and Dang quiz!"),
             ("ding", f"Today, {topic}!"), ("dang", "Shout your answer before the timer runs out! Ready? Let's go!")]
    outro = [("dang", "Wow! You did it! You're a quiz superstar!")]
    if next_topic:
        outro.append(("ding", f"Next time, {next_topic}! See you soon!"))
    outro.append(("both", "Bye bye!"))
    lv = []
    for (t, s, say_), rounds in zip(LEVELS, levels):
        lv.append(dict(title=t, sub=s, say=say_, rounds=rounds))
    return dict(title=title, theme=theme, showcase=showcase, intro=intro, outro=outro, levels=lv, bye=bye)


def short(title, theme, hook, rounds, showcase=()):
    return dict(title=title, theme=theme, showcase=list(showcase), intro=[("ding", hook)],
                outro=[("dang", rr) for rr in ["How many did you get? Play again!"]], levels=[dict(rounds=rounds)], bye="How many?")
