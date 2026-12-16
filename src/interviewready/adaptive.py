"""Adaptive testing with a one-parameter (Rasch) item response model.

Each question has a difficulty b (easy -1.0, medium 0.0, hard +1.2). After
every answer we update the candidate's ability theta by maximum a posteriori
on a grid with a standard normal prior, then serve the level whose
difficulty is closest to theta (the most informative next question).
Ability is reported on a 0-100 scale.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

B = {1: -1.0, 2: 0.0, 3: 1.2}
GRID = np.linspace(-3.5, 3.5, 141)
PRIOR = -0.5 * GRID ** 2


def p_correct(theta, b):
    return 1.0 / (1.0 + np.exp(-(theta - b)))


@dataclass
class Tracker:
    answers: list = field(default_factory=list)  # (level, topic, correct, seconds)

    def add(self, level: int, topic: str, correct: bool, seconds: float = 0.0) -> None:
        self.answers.append((level, topic, bool(correct), float(seconds)))

    @property
    def theta(self) -> float:
        if not self.answers:
            return 0.0
        ll = PRIOR.copy()
        for lv, _, ok, _ in self.answers:
            p = p_correct(GRID, B[lv])
            ll += np.log(p if ok else 1 - p)
        return float(GRID[int(np.argmax(ll))])

    @property
    def score(self) -> int:
        """0-100: chance of solving a medium question, so 50 = medium level."""
        return int(round(100 * float(p_correct(self.theta, 0.0))))

    def next_level(self) -> int:
        th = self.theta
        return min(B, key=lambda lv: abs(B[lv] - th))

    @property
    def accuracy(self) -> float:
        return sum(a[2] for a in self.answers) / len(self.answers) if self.answers else 0.0

    def by_topic(self) -> dict[str, tuple[int, int]]:
        out: dict[str, list[int]] = {}
        for _, t, ok, _ in self.answers:
            c = out.setdefault(t, [0, 0])
            c[0] += ok
            c[1] += 1
        return {t: (c[0], c[1]) for t, c in out.items()}

    @property
    def avg_seconds(self) -> float:
        secs = [a[3] for a in self.answers if a[3] > 0]
        return sum(secs) / len(secs) if secs else 0.0

    def to_dict(self) -> dict:
        return {"answers": self.answers}

    @classmethod
    def from_dict(cls, d: dict) -> Tracker:
        return cls(answers=[tuple(a) for a in d.get("answers", [])])


def level_name(score: int) -> str:
    if score >= 85:
        return "Expert"
    if score >= 70:
        return "Advanced"
    if score >= 55:
        return "Proficient"
    if score >= 40:
        return "Developing"
    return "Beginner"


def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))
