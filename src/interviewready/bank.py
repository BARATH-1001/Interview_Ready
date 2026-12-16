"""Question type and helpers shared by every multiple-choice round."""

from __future__ import annotations

import hashlib
import numbers
import random
from dataclasses import dataclass, field

ROUNDS = {
    "aptitude": "Quantitative aptitude",
    "reasoning": "Logical reasoning",
    "technical": "Technical",
    "communication": "Communication",
    "hr": "HR interview",
}
MCQ_ROUNDS = ("aptitude", "reasoning", "technical")

NAMES = ["Arjun", "Priya", "Karthik", "Ananya", "Rahul", "Divya", "Vikram", "Meena",
         "Suresh", "Kavya", "Rohit", "Lakshmi", "Aditya", "Sneha", "Manoj", "Pooja"]
CITIES = ["Chennai", "Bengaluru", "Hyderabad", "Pune", "Mumbai", "Delhi", "Kochi",
          "Coimbatore", "Madurai", "Jaipur", "Kolkata", "Ahmedabad"]


@dataclass
class Question:
    round: str
    topic: str
    level: int  # 1 easy, 2 medium, 3 hard
    text: str
    options: list[str]
    answer: int  # index into options
    explanation: str
    code: str = ""  # optional code block shown under the text
    qid: str = field(default="")

    def __post_init__(self) -> None:
        if not self.qid:
            h = hashlib.md5((self.text + self.code).encode()).hexdigest()[:10]
            self.qid = f"{self.round}:{self.topic}:{h}"

    @property
    def correct(self) -> str:
        return self.options[self.answer]


def fmt(x: float) -> str:
    """Numbers the way an Indian aptitude paper prints them."""
    if isinstance(x, float) and x.is_integer():
        x = int(x)
    if isinstance(x, int):
        return _indian(x)
    whole = int(x)
    frac = f"{abs(x) - abs(whole):.2f}".rstrip("0").rstrip(".")[1:]
    return _indian(whole) + frac


def _indian(n: int) -> str:
    """Indian digit grouping: 12,34,567."""
    s = str(abs(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return ("-" if n < 0 else "") + s


def rupees(x: float) -> str:
    return "₹" + fmt(x)


def mcq(rng: random.Random, correct, wrong: list, render=fmt,
        fallback: tuple = ("None of these", "Cannot be determined", "Error")) -> tuple[list[str], int]:
    """Four options: the right one plus three distinct distractors, shuffled."""
    right = render(correct)
    seen = {right}
    opts = []
    for w in wrong:
        if isinstance(w, numbers.Real) and w <= 0:
            continue
        r = render(w)
        if r not in seen:
            seen.add(r)
            opts.append(r)
        if len(opts) == 3:
            break
    k = 1
    while len(opts) < 3:  # pad with near misses if the distractors collided
        for cand in (correct + k, correct - k) if isinstance(correct, numbers.Real) else ():
            r = render(cand)
            if r not in seen and cand > 0:
                seen.add(r)
                opts.append(r)
                if len(opts) == 3:
                    break
        k += 1
        if k > 50:
            break
    for f in fallback:
        if len(opts) == 3:
            break
        if f not in seen:
            seen.add(f)
            opts.append(f)
    opts.append(right)
    rng.shuffle(opts)
    return opts, opts.index(right)
