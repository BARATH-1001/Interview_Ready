"""Turn round scores into a placement-readiness level and a ₹ package target.

Company tiers and packages are the fresher programmes most Indian campus
drives offer, with CTCs as publicly reported for the 2025-26 hiring season
(blogs and salary sites; offer letters are the final word). The market
range comes from real fresher job posts (see scripts/build_salary.py).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

WEIGHTS = {"aptitude": 0.2, "reasoning": 0.2, "technical": 0.25, "communication": 0.15, "hr": 0.2}


@dataclass(frozen=True)
class Tier:
    key: str
    name: str
    lpa: tuple[float, float]
    examples: str
    needs: dict  # round -> minimum score
    overall: int


TIERS = [
    Tier("mass", "Mass-recruiter roles", (3.3, 4.5),
         "TCS Ninja, Infosys Systems Engineer, Wipro Elite, Cognizant GenC, Accenture ASE",
         {"aptitude": 50, "reasoning": 50, "communication": 45}, 55),
    Tier("digital", "Digital / premium service roles", (6.0, 7.5),
         "TCS Digital, Infosys Digital Specialist Engineer, Wipro Turbo, Cognizant GenC Next, "
         "Accenture Advanced ASE",
         {"aptitude": 60, "reasoning": 60, "technical": 65, "communication": 55, "hr": 55}, 68),
    Tier("specialist", "Specialist / prime roles", (8.0, 11.5),
         "TCS Prime, Infosys Specialist Programmer, and similar high-skill tracks",
         {"aptitude": 70, "reasoning": 70, "technical": 80, "communication": 60, "hr": 60}, 80),
]
TIER_SOURCE = ("Reported fresher CTCs, 2025-26 hiring (e.g. TCS Ninja ₹3.36 L, Digital ₹7 L, Prime ₹9.1-11.6 L; "
               "Infosys SE ₹3.6 L, DSE ₹6.25 L, SP ₹8-9.5 L; Wipro Elite ₹3.5 L, Turbo ₹6.5 L; "
               "Cognizant GenC ₹4 L, GenC Next ₹6.75 L; Accenture ASE ₹4.5 L, AASE ₹6.5 L).")


def overall(scores: dict[str, int]) -> int:
    got = {k: v for k, v in scores.items() if v is not None and k in WEIGHTS}
    if not got:
        return 0
    w = sum(WEIGHTS[k] for k in got)
    return int(round(sum(WEIGHTS[k] * v for k, v in got.items()) / w))


def readiness_label(score: int) -> str:
    if score >= 80:
        return "Placement ready: top tier"
    if score >= 68:
        return "Placement ready"
    if score >= 55:
        return "Almost ready"
    if score >= 40:
        return "Developing"
    return "Getting started"


def best_tier(scores: dict[str, int]) -> tuple[Tier | None, list[str]]:
    """Highest tier whose overall and per-round bars are all met, plus what blocks the next tier."""
    ov = overall(scores)
    best = None
    blockers: list[str] = []
    for t in TIERS:
        gaps = [f"{k} {scores.get(k) or 0} → {v}" for k, v in t.needs.items() if (scores.get(k) or 0) < v]
        if ov < t.overall:
            gaps.insert(0, f"overall {ov} → {t.overall}")
        if gaps:
            blockers = gaps
            break
        best = t
    return best, blockers


def next_tier(best: Tier | None) -> Tier | None:
    if best is None:
        return TIERS[0]
    i = TIERS.index(best)
    return TIERS[i + 1] if i + 1 < len(TIERS) else None


class SalaryTable:
    def __init__(self, path: Path):
        self.t = json.loads(Path(path).read_text())
        self.qs = sorted(float(q) for q in self.t["resid_q"])

    @property
    def tracks(self) -> list[str]:
        return list(self.t["track"])

    @property
    def cities(self) -> list[str]:
        order = ["Bengaluru", "Hyderabad", "Chennai", "Pune", "Mumbai", "Delhi NCR", "Other cities"]
        return [c for c in order if c in self.t["city"]] + [c for c in self.t["city"] if c not in order]

    def q(self, track: str, city: str, q: float) -> float:
        qq = min(self.qs, key=lambda v: abs(v - q))
        lg = (self.t["mu"] + self.t["track"].get(track, 0.0) + self.t["city"].get(city, 0.0)
              + self.t["resid_q"][str(round(qq, 2))])
        return float(np.exp(lg))

    def market(self, track: str, city: str) -> dict:
        return {"p25": self.q(track, city, 0.25), "p50": self.q(track, city, 0.5),
                "p75": self.q(track, city, 0.75), "p90": self.q(track, city, 0.9)}


@dataclass
class Package:
    low: float
    high: float
    tier: Tier | None
    market: dict
    note: str


def package(scores: dict[str, int], table: SalaryTable, track: str, city: str) -> Package:
    best, _ = best_tier(scores)
    m = table.market(track, city)
    ov = overall(scores)
    if best is None:
        # not yet at mass-recruiter level: the lower part of the fresher market
        lo, hi = table.q(track, city, 0.1), table.q(track, city, 0.4)
        note = ("Below the usual campus-drive bar today. Small companies and startups hire at this level; "
                "clearing the next tier lifts your package quickly.")
    else:
        lo, hi = best.lpa
        # position inside the tier band by how far above its overall bar the candidate is
        nt = next_tier(best)
        top = nt.overall if nt else 100
        frac = float(np.clip((ov - best.overall) / max(top - best.overall, 1), 0, 1))
        span = hi - lo
        lo, hi = lo + 0.5 * span * frac, lo + span * (0.5 + 0.5 * frac)
        note = f"Based on the {best.name.lower()} you qualify for today."
    return Package(low=round(lo, 1), high=round(hi, 1), tier=best, market=m, note=note)
