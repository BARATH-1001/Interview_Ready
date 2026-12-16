"""Quantitative aptitude questions, generated so every answer is computed, not typed.

Topics follow the usual Indian placement papers (TCS NQT, Infosys, Wipro, AMCAT):
percentages, profit and loss, interest, time and work, speed and distance,
ratios, averages, ages, number system and probability. Distractors are the
answers you get from common mistakes, so a wrong pick tells us something.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction

from .bank import NAMES, Question, fmt, mcq, rupees


def percentages(rng: random.Random, level: int) -> Question:
    if level == 1:
        p = rng.choice([5, 10, 12, 15, 20, 25, 30, 40])
        n = rng.choice(range(200, 2001, 40))
        ans = n * p // 100 if n * p % 100 == 0 else n * p / 100
        text = f"What is {p}% of {fmt(n)}?"
        wrong = [n * (p + 10) / 100, n * p / 10, n - ans]
        expl = f"{p}% of {fmt(n)} = {fmt(n)} × {p}/100 = {fmt(ans)}."
    elif level == 2:
        name = rng.choice(NAMES)
        sal = rng.choice(range(20000, 80001, 2000))
        up = rng.choice([10, 20, 25])
        down = rng.choice([10, 20, 25])
        ans = sal * (100 + up) * (100 - down) / 10000
        text = (f"{name}'s monthly salary of {rupees(sal)} is first increased by {up}% "
                f"and then decreased by {down}%. What is the new salary?")
        wrong = [sal * (100 + up - down) / 100, sal * (100 - up) * (100 + down) / 10000 + 500,
                 sal * (100 + up) / 100]
        expl = (f"{rupees(sal)} × {100 + up}/100 × {100 - down}/100 = {rupees(ans)}. "
                "Successive changes multiply; they do not simply add.")
        opts, k = mcq(rng, ans, wrong, rupees)
        return Question("aptitude", "Percentages", level, text, opts, k, expl)
    else:
        p = rng.choice([10, 20, 25, 50])
        # price up p% -> consumption must fall by p/(100+p) to keep spend same
        ans = Fraction(100 * p, 100 + p)
        text = (f"The price of petrol rises by {p}%. By what percent must a family cut "
                "its consumption so that its spending stays the same?")
        wrong = [Fraction(p), Fraction(100 * p, 100 - p) if p < 100 else Fraction(p + 5),
                 Fraction(p, 2)]
        expl = f"Cut = {p}/(100+{p}) × 100 = {_pct(ans)}%."
        opts, k = mcq(rng, ans, wrong, lambda f: _pct(f) + "%")
        return Question("aptitude", "Percentages", level, text, opts, k, expl)
    opts, k = mcq(rng, ans, wrong)
    return Question("aptitude", "Percentages", level, text, opts, k, expl)


def _pct(f: Fraction) -> str:
    f = Fraction(f)
    if f.denominator == 1:
        return str(f.numerator)
    whole, rem = divmod(f.numerator, f.denominator)
    if (100 * rem) % f.denominator == 0 or f.denominator in (2, 4, 5, 8):
        return fmt(float(f))
    return f"{whole} {rem}/{f.denominator}" if whole else f"{rem}/{f.denominator}"


def profit_loss(rng: random.Random, level: int) -> Question:
    if level == 1:
        cp = rng.choice(range(200, 5001, 50))
        p = rng.choice([10, 20, 25, 40, 50])
        sp = cp * (100 + p) / 100
        text = f"A shopkeeper buys a phone cover for {rupees(cp)} and sells it at {p}% profit. Find the selling price."
        wrong = [cp + p, cp * (100 - p) / 100, cp * p / 100]
        expl = f"SP = CP × (100 + profit%)/100 = {rupees(cp)} × {100 + p}/100 = {rupees(sp)}."
        opts, k = mcq(rng, sp, wrong, rupees)
    elif level == 2:
        cp = rng.choice(range(400, 4001, 100))
        sp = cp + rng.choice([cp // 10, cp // 5, cp // 4])
        ans = Fraction(sp - cp, cp) * 100
        text = f"An article bought for {rupees(cp)} is sold for {rupees(sp)}. What is the profit percent?"
        wrong = [Fraction(sp - cp, sp) * 100, Fraction(sp - cp), ans + 5]
        expl = f"Profit% = (SP − CP)/CP × 100 = {sp - cp}/{cp} × 100 = {_pct(ans)}%."
        opts, k = mcq(rng, ans, wrong, lambda f: _pct(f) + "%")
    else:
        mark, disc = rng.choice([(20, 10), (25, 10), (40, 10), (40, 20), (50, 10), (50, 20),
                                 (40, 25), (50, 25), (60, 25)])
        ans = Fraction((100 + mark) * (100 - disc), 100) - 100
        text = (f"A dealer marks his goods {mark}% above cost price and gives a {disc}% discount. "
                "What is his profit percent?")
        wrong = [Fraction(mark - disc), Fraction(mark + disc), ans + 5]
        expl = (f"Take CP = 100. Marked price = {100 + mark}. After {disc}% off: "
                f"{100 + mark} × {100 - disc}/100 = {fmt(float(ans + 100))}. Profit = {_pct(ans)}%.")
        opts, k = mcq(rng, ans, wrong, lambda f: _pct(f) + "%")
    return Question("aptitude", "Profit and loss", level, text, opts, k, expl)


def interest(rng: random.Random, level: int) -> Question:
    name = rng.choice(NAMES)
    if level == 1:
        p = rng.choice(range(5000, 50001, 1000))
        r = rng.choice([5, 6, 8, 10, 12])
        t = rng.choice([2, 3, 4, 5])
        ans = p * r * t / 100
        text = f"{name} deposits {rupees(p)} at {r}% simple interest per year. Find the interest after {t} years."
        wrong = [p * r / 100, p * ((1 + r / 100) ** t - 1), p + ans]
        expl = f"SI = P × R × T / 100 = {fmt(p)} × {r} × {t} / 100 = {rupees(ans)}."
    elif level == 2:
        p = rng.choice(range(10000, 100001, 10000))
        r = rng.choice([10, 20])
        ans = p * ((1 + r / 100) ** 2 - 1)
        text = f"Find the compound interest on {rupees(p)} at {r}% per year for 2 years, compounded yearly."
        wrong = [p * r * 2 / 100, p * (1 + r / 100) ** 2, ans + p * r / 100]
        expl = f"CI = P[(1 + R/100)² − 1] = {fmt(p)} × [{fmt((1 + r / 100) ** 2)} − 1] = {rupees(ans)}."
    else:
        r = rng.choice([5, 10, 20])
        p = rng.choice(range(10000, 50001, 5000))
        ans = p * (r / 100) ** 2
        text = (f"The difference between compound and simple interest on a sum for 2 years at {r}% "
                f"per year is {rupees(ans)}. Find the sum.")
        wrong = [ans * 100 / r, p / 2, p * 2]
        ans, p = p, ans  # the answer is the principal
        expl = f"For 2 years, CI − SI = P(R/100)². So P = {rupees(p)} ÷ ({r}/100)² = {rupees(ans)}."
    opts, k = mcq(rng, ans, wrong, rupees)
    return Question("aptitude", "Interest", level, text, opts, k, expl)


def time_work(rng: random.Random, level: int) -> Question:
    a_, b_ = rng.sample(NAMES, 2)
    if level == 1:
        a, b = rng.choice([(10, 15), (12, 24), (20, 30), (6, 12), (15, 30), (12, 36)])
        ans = Fraction(a * b, a + b)
        text = f"{a_} can finish a project in {a} days and {b_} in {b} days. Working together, how many days will they take?"
        wrong = [Fraction(a + b, 2), Fraction(a + b), Fraction(abs(b - a))]
        expl = f"Together per day: 1/{a} + 1/{b} = {Fraction(1, a) + Fraction(1, b)}. Days = {_frac(ans)}."
    elif level == 2:
        a, b, c = rng.choice([(10, 12, 15), (12, 15, 20), (20, 30, 60), (6, 12, 24)])
        ans = 1 / (Fraction(1, a) + Fraction(1, b) + Fraction(1, c))
        text = f"Three developers can finish a module alone in {a}, {b} and {c} days. How long will all three take together?"
        wrong = [Fraction(a + b + c, 3), Fraction(min(a, b, c), 2), ans + 1]
        expl = f"1/{a} + 1/{b} + 1/{c} = {1 / ans} per day, so {_frac(ans)} days."
    else:
        a, b = rng.choice([(12, 18), (15, 20), (10, 15), (20, 30)])
        d = rng.choice([2, 3, 4])
        left = 1 - d * (Fraction(1, a) + Fraction(1, b))
        ans = left * b
        text = (f"{a_} and {b_} can do a job in {a} and {b} days. They start together, but {a_} "
                f"leaves after {d} days. In how many more days will {b_} finish the rest?")
        wrong = [left * a, Fraction(b - d), ans + 1]
        expl = (f"In {d} days they finish {d} × (1/{a} + 1/{b}) = {1 - left}. "
                f"Left = {left}; {b_} needs {left} × {b} = {_frac(ans)} days.")
    opts, k = mcq(rng, ans, wrong, lambda f: _frac(f) + " days")
    return Question("aptitude", "Time and work", level, text, opts, k, expl)


def _frac(f) -> str:
    f = Fraction(f).limit_denominator(1000)
    if f.denominator == 1:
        return str(f.numerator)
    whole, rem = divmod(f.numerator, f.denominator)
    return f"{whole} {rem}/{f.denominator}" if whole else f"{rem}/{f.denominator}"


def speed(rng: random.Random, level: int) -> Question:
    if level == 1:
        s = rng.choice([36, 45, 54, 60, 72, 90])
        t = rng.choice([2, 3, 4, 5])
        ans = s * t
        text = f"A car travels at {s} km/h for {t} hours. How far does it go?"
        wrong = [s + t, s * t / 2, s * (t + 1)]
        expl = f"Distance = speed × time = {s} × {t} = {ans} km."
        opts, k = mcq(rng, ans, wrong, lambda x: fmt(x) + " km")
    elif level == 2:
        length = rng.choice([120, 150, 180, 200, 240, 300])
        s = rng.choice([36, 54, 72, 90, 108])
        ms = Fraction(s * 5, 18)
        ans = Fraction(length) / ms
        text = f"A train {length} m long runs at {s} km/h. How long does it take to cross a signal pole?"
        wrong = [Fraction(length, s), ans * 2, ans + 3]
        expl = f"{s} km/h = {s} × 5/18 = {_frac(ms)} m/s. Time = {length} ÷ {_frac(ms)} = {_frac(ans)} s."
        opts, k = mcq(rng, ans, wrong, lambda f: _frac(f) + " seconds")
    else:
        u, v = rng.choice([(40, 60), (30, 60), (60, 90), (45, 90), (20, 30)])
        ans = Fraction(2 * u * v, u + v)
        text = (f"A bus goes from Chennai to Vellore at {u} km/h and returns at {v} km/h. "
                "What is its average speed for the whole trip?")
        wrong = [Fraction(u + v, 2), Fraction(v - u), ans + 4]
        expl = f"Equal distances: average = 2uv/(u + v) = 2 × {u} × {v}/{u + v} = {_frac(ans)} km/h (not the simple average)."
        opts, k = mcq(rng, ans, wrong, lambda f: _frac(f) + " km/h")
    return Question("aptitude", "Speed and distance", level, text, opts, k, expl)


def ratio(rng: random.Random, level: int) -> Question:
    a_, b_ = rng.sample(NAMES, 2)
    if level == 1:
        x, y = rng.choice([(2, 3), (3, 5), (4, 5), (5, 7), (1, 4), (3, 7)])
        total = (x + y) * rng.choice(range(100, 2001, 100))
        ans = total * x // (x + y)
        text = f"{rupees(total)} is shared between {a_} and {b_} in the ratio {x}:{y}. How much does {a_} get?"
        wrong = [total * y // (x + y), total // 2, total * x // y]
        expl = f"{a_}'s share = {x}/({x}+{y}) × {fmt(total)} = {rupees(ans)}."
        opts, k = mcq(rng, ans, wrong, rupees)
    elif level == 2:
        a, b = rng.choice([(2, 3), (3, 4), (4, 5)])
        c, d = rng.choice([(5, 6), (2, 5), (3, 7)])
        # A:B = a:b, B:C = c:d -> A:B:C = a*c : b*c : b*d
        r = [a * c, b * c, b * d]
        g = math.gcd(math.gcd(r[0], r[1]), r[2])
        r = [v // g for v in r]
        right = ":".join(map(str, r))
        text = f"If A:B = {a}:{b} and B:C = {c}:{d}, find A:B:C."
        wrongs = [f"{a}:{b}:{d}", f"{a * d}:{b * c}:{b * d}", f"{a}:{b * c}:{d}"]
        opts = list(dict.fromkeys([right] + [w for w in wrongs if w != right]))[:4]
        while len(opts) < 4:
            opts.append(f"{r[0] + len(opts)}:{r[1]}:{r[2]}")
        rng.shuffle(opts)
        k = opts.index(right)
        expl = f"Make B equal: A:B = {a * c}:{b * c}, B:C = {b * c}:{b * d}. So A:B:C = {right}."
    else:
        m, w = rng.choice([(3, 2), (5, 3), (7, 3), (4, 1)])
        total = (m + w) * rng.choice([4, 5, 6, 8, 10])
        milk, water = total * m // (m + w), total * w // (m + w)
        # add water x so ratio becomes m : (w+1) style -> choose target ratio m:(w+?) solvable
        tw = water + rng.choice([milk // m, 2 * milk // m])  # integer addition
        x = tw - water
        g = math.gcd(milk, tw)
        text = (f"A {total}-litre mixture has milk and water in the ratio {m}:{w}. How much water must "
                f"be added to make the ratio {milk // g}:{tw // g}?")
        ans = x
        wrong = [x + w, x * 2, max(1, x - w)]
        expl = (f"Milk = {milk} L, water = {water} L. Milk stays {milk} L, so water must become "
                f"{milk} × {tw // g}/{milk // g} = {tw} L. Add {tw} − {water} = {x} L.")
        opts, k = mcq(rng, ans, wrong, lambda v: fmt(v) + " litres")
    return Question("aptitude", "Ratio and mixtures", level, text, opts, k, expl)


def averages(rng: random.Random, level: int) -> Question:
    if level == 1:
        xs = rng.sample(range(40, 100), 5)
        ans = Fraction(sum(xs), 5)
        text = f"A student's marks in five subjects are {', '.join(map(str, xs))}. Find the average."
        wrong = [Fraction(max(xs) + min(xs), 2), ans + 2, Fraction(sum(xs), 4)]
        opts, k = mcq(rng, ans, wrong, _frac)
        expl = f"Average = {sum(xs)}/5 = {_frac(ans)}."
    elif level == 2:
        n = rng.choice([10, 15, 20, 25])
        avg = rng.choice(range(20, 41))
        j = rng.choice([1, 2, 3])
        new = avg + (n + 1) * j
        text = (f"The average age of {n} employees in a team is {avg} years. When the manager joins, "
                f"the average becomes {avg + j} years. How old is the manager?")
        opts, k = mcq(rng, new, [avg + j, avg + n * j, new - j])
        expl = f"Manager = {n + 1} × {avg + j} − {n} × {avg} = {new} years."
    else:
        n = rng.choice([40, 50, 60])
        avg = rng.choice([60, 65, 70])
        wrong_mark, right_mark = rng.choice([(36, 63), (48, 84), (27, 72), (45, 54)])
        ans = Fraction(n * avg - wrong_mark + right_mark, n)
        text = (f"The average of {n} marks was found to be {avg}. Later it was found that a mark of "
                f"{right_mark} was read as {wrong_mark}. What is the correct average?")
        opts, k = mcq(rng, ans, [Fraction(avg) - (ans - avg), Fraction(avg + 1), ans + 1], _frac)
        expl = f"Correct total = {n} × {avg} − {wrong_mark} + {right_mark} = {n * avg - wrong_mark + right_mark}. Average = {_frac(ans)}."
    return Question("aptitude", "Averages", level, text, opts, k, expl)


def ages(rng: random.Random, level: int) -> Question:
    a_, b_ = rng.sample(NAMES, 2)
    if level <= 2:
        son = rng.choice(range(5, 16))
        mult = rng.choice([3, 4])
        father = son * mult
        yrs = rng.choice([5, 10])
        text = (f"{a_}'s father is {mult} times as old as {a_}. In {yrs} years, the sum of their "
                f"ages will be {father + son + 2 * yrs}. How old is {a_} now?")
        opts, k = mcq(rng, son, [son + yrs, father // 2, son - 2])
        expl = f"Let {a_} = x. x + {mult}x + {2 * yrs} = {father + son + 2 * yrs}, so {mult + 1}x = {father + son}, x = {son}."
    else:
        x, y = rng.choice([(5, 4), (4, 3), (3, 2), (7, 5), (6, 5), (5, 3)])
        m = rng.choice(range(4, 9))
        a, b = x * m, y * m
        ago = rng.choice(range(2, 6))
        r1 = Fraction(a - ago, b - ago)
        text = (f"The ratio of the present ages of {a_} and {b_} is {x}:{y}. "
                f"{ago} years ago, it was {r1.numerator}:{r1.denominator}. What is {a_}'s present age?")
        opts, k = mcq(rng, a, [b, a + ago, a - ago])
        expl = (f"Let the ages be {x}k and {y}k. ({x}k − {ago})/({y}k − {ago}) = {r1.numerator}/{r1.denominator} "
                f"gives k = {m}, so {a_} is {x} × {m} = {a}.")
    return Question("aptitude", "Ages", level, text, opts, k, expl)


def numbers(rng: random.Random, level: int) -> Question:
    if level == 1:
        a, b = rng.choice([(12, 18), (24, 36), (15, 25), (16, 40), (21, 35), (18, 27)])
        ans = math.lcm(a, b)
        text = f"Find the LCM of {a} and {b}."
        opts, k = mcq(rng, ans, [math.gcd(a, b), a * b, ans * 2])
        expl = f"LCM({a}, {b}) = {a} × {b} ÷ HCF = {a * b} ÷ {math.gcd(a, b)} = {ans}."
    elif level == 2:
        a, b, c = rng.choice([(6, 8, 12), (4, 6, 10), (8, 12, 15), (5, 6, 8)])
        r = rng.choice([1, 2, 3])
        ans = math.lcm(a, b, c) + r
        text = (f"What is the smallest number which leaves remainder {r} when divided by "
                f"{a}, {b} and {c}?")
        opts, k = mcq(rng, ans, [math.lcm(a, b, c), ans + math.lcm(a, b, c), a * b * c + r])
        expl = f"LCM({a}, {b}, {c}) = {math.lcm(a, b, c)}; add the remainder: {ans}."
    else:
        base = rng.choice([7, 3, 2, 9])
        p = rng.choice(range(23, 99))
        ans = pow(base, p, 10)
        text = f"What is the unit digit of {base}^{p}?"
        opts, k = mcq(rng, ans, [(ans + 2) % 10, (ans + 4) % 10, (ans + 6) % 10 or 5])
        cyc = [pow(base, i, 10) for i in range(1, 5)]
        expl = f"Unit digits of {base}^n repeat {cyc}. {p} mod 4 = {p % 4 or 4} → {ans}."
    return Question("aptitude", "Number system", level, text, opts, k, expl)


def probability(rng: random.Random, level: int) -> Question:
    if level == 1:
        target = rng.choice([7, 8, 6, 9])
        ways = sum(1 for i in range(1, 7) for j in range(1, 7) if i + j == target)
        ans = Fraction(ways, 36)
        text = f"Two dice are thrown. What is the probability that the sum is {target}?"
        opts, k = mcq(rng, ans, [Fraction(ways, 12), Fraction(1, 6) if ans != Fraction(1, 6) else Fraction(1, 9),
                                 Fraction(ways + 1, 36)], lambda f: f"{f.numerator}/{f.denominator}")
        expl = f"{ways} favourable outcomes out of 36 → {ans}."
    else:
        r, b = rng.choice([(4, 6), (5, 3), (3, 7), (6, 4)])
        n = r + b
        ans = Fraction(r * (r - 1), n * (n - 1))
        text = f"A bag has {r} red and {b} blue balls. Two balls are drawn without replacement. Probability both are red?"
        opts, k = mcq(rng, ans, [Fraction(r * r, n * n), Fraction(r, n), Fraction(r * (r - 1), n * n)],
                      lambda f: f"{f.numerator}/{f.denominator}")
        expl = f"({r}/{n}) × ({r - 1}/{n - 1}) = {ans}."
    return Question("aptitude", "Probability", level, text, opts, k, expl)


GENERATORS = {
    "Percentages": percentages,
    "Profit and loss": profit_loss,
    "Interest": interest,
    "Time and work": time_work,
    "Speed and distance": speed,
    "Ratio and mixtures": ratio,
    "Averages": averages,
    "Ages": ages,
    "Number system": numbers,
    "Probability": probability,
}


def make(rng: random.Random, level: int, topic: str | None = None) -> Question:
    topic = topic or rng.choice(list(GENERATORS))
    return GENERATORS[topic](rng, level)
