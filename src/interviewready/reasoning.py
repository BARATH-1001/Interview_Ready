"""Logical reasoning questions, generated and solved by code.

Number and letter series, coding-decoding, blood relations, directions,
odd one out, calendars, clocks, syllogisms and seating arrangements: the
standard reasoning section of Indian placement tests.
"""

from __future__ import annotations

import datetime as dt
import math
import random
import string

from .bank import NAMES, Question, mcq

ABC = string.ascii_uppercase


def number_series(rng: random.Random, level: int) -> Question:
    kind = rng.choice({1: ["ap", "gp"], 2: ["sq", "diff", "alt"], 3: ["diff2", "mulsum", "cube"]}[level])
    a = rng.randint(2, 12)
    if kind == "ap":
        d = rng.randint(3, 15)
        seq = [a + i * d for i in range(6)]
        why = f"Add {d} each time."
    elif kind == "gp":
        r = rng.choice([2, 3])
        seq = [a * r ** i for i in range(6)]
        why = f"Multiply by {r} each time."
    elif kind == "sq":
        s = rng.randint(2, 8)
        seq = [(s + i) ** 2 + (1 if a % 2 else 0) for i in range(6)]
        why = "Consecutive squares" + (" plus 1." if a % 2 else ".")
    elif kind == "diff":
        d = rng.randint(1, 4)
        seq = [a]
        for i in range(5):
            seq.append(seq[-1] + d * (i + 1))
        why = f"Differences grow: {d}, {2 * d}, {3 * d}, …"
    elif kind == "alt":
        p, q = rng.randint(2, 9), rng.randint(2, 6)
        seq = [a]
        for i in range(5):
            seq.append(seq[-1] + p if i % 2 == 0 else seq[-1] * 2 - q)
        why = f"Alternately +{p} and ×2 − {q}."
    elif kind == "diff2":
        seq = [a]
        diffs = [rng.randint(1, 3)]
        for _ in range(4):
            diffs.append(diffs[-1] * 2)
        for d in diffs:
            seq.append(seq[-1] + d)
        why = f"Differences double: {', '.join(map(str, diffs))}."
    elif kind == "mulsum":
        seq = [a]
        for i in range(5):
            seq.append(seq[-1] * 2 + (i + 1))
        why = "×2 + 1, ×2 + 2, ×2 + 3, …"
    else:
        s = rng.randint(1, 4)
        seq = [(s + i) ** 3 - (s + i) for i in range(6)]
        why = "n³ − n for consecutive n."
    ans = seq[-1]
    shown = ", ".join(map(str, seq[:-1])) + ", ?"
    d = seq[-1] - seq[-2]
    opts, k = mcq(rng, ans, [ans + d // 2 + 1, ans - 1, seq[-2] + 2 * d + 3])
    return Question("reasoning", "Number series", level, f"Find the next number: {shown}", opts, k, why)


def letter_series(rng: random.Random, level: int) -> Question:
    start = rng.randint(0, 8)
    step = rng.randint(1, 3) + (level - 1)
    seq = [ABC[(start + i * step + (i * (i - 1) // 2 if level == 3 else 0)) % 26] for i in range(5)]
    ans = seq[-1]
    shown = ", ".join(seq[:-1]) + ", ?"
    why = (f"Move {step} letters forward each time." if level < 3
           else f"Gaps grow by one: +{step}, +{step + 1}, +{step + 2}, …")
    wrong = [ABC[(ABC.index(ans) + o) % 26] for o in (1, -1, 2)]
    opts, k = mcq(rng, ans, wrong, str)
    return Question("reasoning", "Letter series", level, f"Find the next letter: {shown}", opts, k, why)


def coding(rng: random.Random, level: int) -> Question:
    words = ["CHENNAI", "PYTHON", "SALARY", "OFFER", "CODING", "MENTOR", "SKILL", "CAREER",
             "PLACED", "INTERN", "DEVELOP", "SERVER", "SCRIPT"]
    w1, w2 = rng.sample(words, 2)
    if level == 1:
        s = rng.randint(1, 4)
        enc = lambda w: "".join(ABC[(ABC.index(c) + s) % 26] for c in w)  # noqa: E731
        why = f"Each letter moves {s} place(s) forward."
    elif level == 2:
        s = rng.randint(1, 3)
        enc = lambda w: "".join(ABC[(ABC.index(c) + s) % 26] for c in reversed(w))  # noqa: E731
        why = f"Reverse the word, then move each letter {s} forward."
    else:
        enc = lambda w: "".join(  # noqa: E731
            ABC[(ABC.index(c) + (i + 1)) % 26] for i, c in enumerate(w))
        why = "1st letter +1, 2nd +2, 3rd +3, and so on."
    ans = enc(w2)
    text = f"If {w1} is written as {enc(w1)}, how is {w2} written in that code?"
    def shift(t: str, o: int) -> str:
        return "".join(ABC[(ABC.index(c) + o) % 26] for c in t)
    wrong = [shift(ans, 1), ans[::-1], shift(ans, -1)]
    opts, k = mcq(rng, ans, wrong, str)
    return Question("reasoning", "Coding-decoding", level, text, opts, k, why)


MALE = ["Arjun", "Karthik", "Rahul", "Vikram", "Suresh", "Rohit", "Aditya", "Manoj"]


def blood(rng: random.Random, level: int) -> Question:
    a = rng.choice(MALE)
    b = rng.choice([n for n in NAMES if n != a])
    puzzles = {
        1: [(f"{a} is the son of {b}'s only brother. How is {a} related to {b}?", "Nephew",
             ["Brother", "Cousin", "Son"], f"{b}'s brother's son is {b}'s nephew."),
            (f"Pointing to a girl, {a} said, 'She is the daughter of my mother's only son.' "
             f"How is the girl related to {a}?", "Daughter", ["Sister", "Niece", "Mother"],
             f"{a}'s mother's only son is {a} himself, so the girl is his daughter.")],
        2: [(f"{a}'s father's sister's husband is {b}. How is {b} related to {a}?", "Uncle",
             ["Father", "Grandfather", "Cousin"], "Father's sister is an aunt; her husband is an uncle."),
            ("Introducing a man, a woman said, 'His wife is the only daughter of my mother.' "
             "How is the man related to the woman?", "Husband",
             ["Brother", "Brother-in-law", "Father"],
             "The only daughter of her mother is the woman herself, so the man is her husband.")],
        3: [("A is B's sister. C is B's mother. D is C's father. E is D's mother. How is A related to D?",
             "Granddaughter", ["Daughter", "Grandmother", "Niece"],
             "A is the daughter of C, and C is D's child, so A is D's granddaughter."),
            ("P + Q means P is the brother of Q; P × Q means P is the father of Q; P − Q means P is the "
             "sister of Q. What does X × Y + Z mean about X and Z?", "X is Z's father",
             ["X is Z's uncle", "X is Z's brother", "Z is X's father"],
             "X is Y's father and Y is Z's brother, so X is also Z's father.")],
    }
    text, ans, wrong, why = rng.choice(puzzles[level])
    opts, k = mcq(rng, ans, wrong, str)
    return Question("reasoning", "Blood relations", level, text, opts, k, why)


DIRS = ["North", "East", "South", "West"]
VEC = {"North": (0, 1), "East": (1, 0), "South": (0, -1), "West": (-1, 0)}


def directions(rng: random.Random, level: int) -> Question:
    name = rng.choice(NAMES)
    face = rng.randrange(4)
    x = y = 0
    steps = []
    for i in range(1 + level):
        if i:
            turn = rng.choice(["left", "right"])
            face = (face + (1 if turn == "right" else -1)) % 4
        d = rng.choice([2, 3, 4, 5, 6, 8, 10])
        dx, dy = VEC[DIRS[face]]
        x, y = x + dx * d, y + dy * d
        steps.append((turn if i else DIRS[face], d))
    parts = [f"walks {steps[0][1]} km {steps[0][0]}"] + [f"turns {t} and walks {d} km" for t, d in steps[1:]]
    if level == 1 or (x == 0 or y == 0):
        dist = math.hypot(x, y)
        ans = f"{dist:g} km" if dist.is_integer() else f"√{x * x + y * y} km"
        text = f"{name} " + ", then ".join(parts) + ". How far is " + name + " from the start?"
        wrong_vals = [f"{abs(x) + abs(y)} km", f"{sum(d for _, d in steps)} km",
                      f"{abs(x) + abs(y) + 2} km", f"{abs(abs(x) - abs(y)) + 1} km",
                      f"√{x * x + y * y + 4} km", f"{abs(x) + abs(y) + 5} km"]
        why = f"Net movement: {abs(x)} km {'east' if x >= 0 else 'west'}, {abs(y)} km {'north' if y >= 0 else 'south'}. Straight-line distance = {ans}."
        if ans in wrong_vals:
            wrong_vals = [w for w in wrong_vals if w != ans] + [f"{abs(x) + abs(y) + 4} km"]
        opts, k = mcq(rng, ans, wrong_vals, str)
    else:
        ns = "North" if y > 0 else "South"
        ew = "East" if x > 0 else "West"
        ans = f"{ns}-{ew}"
        text = f"{name} " + ", then ".join(parts) + ". In which direction is " + name + " from the start?"
        opp = {"North": "South", "South": "North", "East": "West", "West": "East"}
        wrong_vals = [f"{opp[ns]}-{ew}", f"{ns}-{opp[ew]}", f"{opp[ns]}-{opp[ew]}"]
        why = f"Net: {abs(x)} km {ew.lower()}, {abs(y)} km {ns.lower()} → {ans}."
        opts, k = mcq(rng, ans, wrong_vals, str)
    return Question("reasoning", "Directions", level, text, opts, k, why)


ODD_FIXED = {
    1: [(["Python", "Java", "C++", "Excel"], "Excel", "The others are programming languages."),
        (["Chennai", "Mumbai", "Kolkata", "Bengaluru"], "Bengaluru", "The others are coastal cities."),
        (["Keyboard", "Mouse", "Scanner", "Monitor"], "Monitor", "The others are input devices.")],
    2: [(["MySQL", "PostgreSQL", "Oracle", "MongoDB"], "MongoDB", "The others are relational (SQL) databases."),
        (["Windows", "Linux", "macOS", "Chrome"], "Chrome", "The others are operating systems; Chrome is a browser."),
        (["HTML", "CSS", "JavaScript", "MySQL"], "MySQL", "The others are front-end web technologies.")],
    3: [(["ACE", "BDF", "GIK", "MOR"], "MOR", "The others skip one letter each time (M→O→Q, not R)."),
        (["TCP", "UDP", "HTTP", "RAM"], "RAM", "The others are network protocols."),
        (["Stack", "Queue", "Linked list", "Binary search"], "Binary search",
         "The others are data structures; binary search is an algorithm.")],
}


def _is_prime(n: int) -> bool:
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def odd_one(rng: random.Random, level: int) -> Question:
    if rng.random() < 0.5:
        items, ans, why = rng.choice(ODD_FIXED[level])
        items = items[:]
    else:
        kind = rng.choice(["prime", "square", "multiple"])
        if kind == "prime":
            good = rng.sample([p for p in range(11, 100) if _is_prime(p)], 3)
            ans = rng.choice([n for n in range(21, 100, 2) if not _is_prime(n) and n % 5])
            why = f"The others are prime; {ans} is not."
        elif kind == "square":
            good = [n * n for n in rng.sample(range(4, 16), 3)]
            ans = rng.choice([n * n + rng.choice([1, 2, 3]) for n in range(4, 16)])
            why = f"The others are perfect squares; {ans} is not."
        else:
            m = rng.choice([6, 7, 8, 9, 11, 13])
            good = [m * n for n in rng.sample(range(3, 15), 3)]
            ans = rng.choice([m * n + rng.choice([1, 2, 3]) for n in range(3, 15)])
            why = f"The others are multiples of {m}; {ans} is not."
        items = [str(g) for g in good] + [str(ans)]
        ans = str(ans)
    rng.shuffle(items)
    return Question("reasoning", "Odd one out", level, "Which one does not belong with the others?",
                    items, items.index(ans), why)


WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def calendar(rng: random.Random, level: int) -> Question:
    if level == 1:
        d0 = dt.date(2025, rng.randint(1, 12), rng.randint(1, 28))
        n = rng.choice([10, 15, 20, 30, 45, 61, 100])
        d1 = d0 + dt.timedelta(days=n)
        text = f"{d0:%d %B %Y} is a {WEEK[d0.weekday()]}. What day of the week is {n} days later?"
        why = f"{n} mod 7 = {n % 7}; move {n % 7} day(s) forward from {WEEK[d0.weekday()]}."
    else:
        y = rng.choice(range(1990, 2031))
        d1 = dt.date(y, rng.randint(1, 12), rng.randint(1, 28))
        text = f"What day of the week was {d1:%d %B %Y}?"
        why = f"Count odd days from a known date: 1 January 2001 was a Monday. {d1:%d %B %Y} is a {WEEK[d1.weekday()]}."
    ans = WEEK[d1.weekday()]
    i = d1.weekday()
    opts, k = mcq(rng, ans, [WEEK[(i + 1) % 7], WEEK[(i - 1) % 7], WEEK[(i + 2) % 7]], str)
    return Question("reasoning", "Calendar", level, text, opts, k, why)


def clock(rng: random.Random, level: int) -> Question:
    h = rng.randint(1, 12)
    m = rng.choice([0, 10, 15, 20, 30, 40, 45, 50]) if level < 3 else rng.choice([5, 25, 35, 55])
    ang = abs(30 * (h % 12) - 5.5 * m)
    ang = min(ang, 360 - ang)
    text = f"What is the angle between the hour and minute hands at {h}:{m:02d}?"
    fmtang = lambda a: (f"{a:g}°")  # noqa: E731
    opts, k = mcq(rng, ang, [abs(30 * h - 6 * m) % 360 or 15, ang + 5, abs(180 - ang) or 90], fmtang)
    why = f"|30 × {h} − 5.5 × {m}| = {abs(30 * (h % 12) - 5.5 * m):g}°; take the smaller angle: {ang:g}°."
    return Question("reasoning", "Clocks", level, text, opts, k, why)


SYLLOGISMS = [
    # (statements, conclusion I, conclusion II, answer)
    ("All developers are engineers. All engineers are graduates.",
     "All developers are graduates.", "All graduates are developers.", "Only I follows"),
    ("Some interns are coders. All coders are learners.",
     "Some interns are learners.", "All learners are interns.", "Only I follows"),
    ("No laptop is a phone. All phones are gadgets.",
     "Some gadgets are not laptops.", "No gadget is a laptop.", "Only I follows"),
    ("All managers are leaders. Some leaders are mentors.",
     "Some managers are mentors.", "Some mentors are leaders.", "Only II follows"),
    ("All trainers are speakers. No speaker is shy.",
     "No trainer is shy.", "Some speakers are trainers.", "Both I and II follow"),
    ("Some books are pens. Some pens are pencils.",
     "Some books are pencils.", "No book is a pencil.", "Either I or II follows"),
    ("All apps are programs. No program is hardware.",
     "No app is hardware.", "Some hardware are apps.", "Only I follows"),
    ("Some students are athletes. No athlete is lazy.",
     "Some students are not lazy.", "All students are lazy.", "Only I follows"),
    ("All ponds are rivers. All rivers are oceans.",
     "Some oceans are ponds.", "All ponds are oceans.", "Both I and II follow"),
    ("No cat is a dog. No dog is a cow.",
     "No cat is a cow.", "Some cats are cows.", "Either I or II follows"),
]
SYL_CHOICES = ["Only I follows", "Only II follows", "Both I and II follow", "Either I or II follows",
               "Neither follows"]


def syllogism(rng: random.Random, level: int) -> Question:
    st, c1, c2, ans = rng.choice(SYLLOGISMS)
    text = f"Statements: {st}\nConclusion I: {c1}\nConclusion II: {c2}\nWhich conclusion(s) follow?"
    wrong = [c for c in SYL_CHOICES if c != ans]
    rng.shuffle(wrong)
    opts, k = mcq(rng, ans, wrong, str)
    why = {"Only I follows": "Conclusion I is forced by the statements; II is not.",
           "Only II follows": "II follows by conversion; I is only possible, not certain.",
           "Both I and II follow": "Both are forced by the statements.",
           "Either I or II follows": "Neither is certain alone, but they form a complementary pair.",
           }[ans]
    return Question("reasoning", "Syllogism", max(level, 2), text, opts, k, why)


def seating(rng: random.Random, level: int) -> Question:
    people = rng.sample(["A", "B", "C", "D", "E"], 5)
    clues = [f"{people[2]} sits in the middle.",
             f"{people[0]} sits at the left end.",
             f"{people[1]} sits between {people[0]} and {people[2]}.",
             f"{people[4]} sits at the right end."]
    q = rng.choice([(3, "Who sits second from the right?"), (1, "Who sits second from the left?"),
                    (4, f"Who sits to the immediate right of {people[3]}?")])
    ans = people[q[0]]
    text = ("Five friends sit in a row facing north. " + " ".join(clues) + " " + q[1])
    others = [p for p in people if p != ans]
    opts, k = mcq(rng, ans, others, str)
    why = f"The row from left to right is {' '.join(people)}."
    return Question("reasoning", "Seating arrangement", max(level, 2), text, opts, k, why)


GENERATORS = {
    "Number series": number_series,
    "Letter series": letter_series,
    "Coding-decoding": coding,
    "Blood relations": blood,
    "Directions": directions,
    "Odd one out": odd_one,
    "Calendar": calendar,
    "Clocks": clock,
    "Syllogism": syllogism,
    "Seating arrangement": seating,
}


def make(rng: random.Random, level: int, topic: str | None = None) -> Question:
    topic = topic or rng.choice(list(GENERATORS))
    return GENERATORS[topic](rng, level)
