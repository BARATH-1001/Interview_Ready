import random
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from interviewready import aptitude, hr, reasoning, technical, verbal
from interviewready.adaptive import Tracker
from interviewready.bank import fmt, mcq
from interviewready.communication import FEATURE_NAMES, feedback, text_features, truncate_words
from interviewready.readiness import SalaryTable, best_tier, overall, package, readiness_label

ROOT = Path(__file__).resolve().parents[1]
MODS = (aptitude, reasoning, technical)


@pytest.mark.parametrize("mod", MODS)
def test_every_generator_gives_four_unique_options(mod):
    for topic in mod.GENERATORS:
        for lv in (1, 2, 3):
            for s in range(40):
                q = mod.make(random.Random(s), lv, topic)
                assert len(q.options) == 4 and len(set(q.options)) == 4, (topic, lv, q.options)
                assert 0 <= q.answer < 4
                assert q.explanation


def test_verbal_items_are_valid():
    for lv in (1, 2, 3):
        for s in range(30):
            q = verbal.make(random.Random(s), lv)
            assert len(set(q.options)) == 4 and q.options[q.answer]


def test_indian_number_format():
    assert fmt(4200) == "4,200"
    assert fmt(120000) == "1,20,000"
    assert fmt(1234567) == "12,34,567"
    assert fmt(37.5) == "37.5"


def test_time_and_work_answer_is_right():
    for s in range(30):
        q = aptitude.time_work(random.Random(s), 1)
        a, b = [int(x) for x in __import__("re").findall(r"in (\d+) days", q.text)]
        assert q.correct.startswith(aptitude._frac(Fraction(a * b, a + b)))


def test_percentage_successive_change():
    q = aptitude.percentages(random.Random(3), 2)
    nums = [int(x.replace(",", "")) for x in __import__("re").findall(r"₹([\d,]+)", q.text)]
    ups = [int(x) for x in __import__("re").findall(r"(\d+)%", q.text)]
    want = nums[0] * (100 + ups[0]) * (100 - ups[1]) / 10000
    assert q.correct == "₹" + fmt(want)


def test_python_output_answer_matches_execution():
    for s in range(30):
        q = technical.python_output(random.Random(s), 2)
        assert technical._run_py(q.code) == q.correct


def test_sql_answer_matches_sqlite():
    for s in range(30):
        q = technical.sql_output(random.Random(s), 3)
        assert technical._run_sql(q.code.split("\n\n")[0]) == q.correct


def test_calendar_uses_real_weekday():
    import datetime as dt
    q = reasoning.calendar(random.Random(1), 2)
    d = dt.datetime.strptime(q.text.split("was ")[1].rstrip("?"), "%d %B %Y").date()
    assert q.correct == reasoning.WEEK[d.weekday()]


def test_mcq_never_emits_non_positive_distractors():
    opts, k = mcq(random.Random(0), 5, [0, -3, 7, 9])
    assert "0" not in opts and "-3" not in opts and opts[k] == "5"


def test_adaptive_moves_up_and_down():
    t = Tracker()
    for _ in range(4):
        t.add(t.next_level(), "x", True)
    assert t.next_level() == 3 and t.score > 70
    t2 = Tracker()
    for _ in range(4):
        t2.add(t2.next_level(), "x", False)
    assert t2.next_level() == 1 and t2.score < 30


def test_readiness_tiers():
    weak = {"aptitude": 30, "reasoning": 35, "technical": 30, "communication": 40, "hr": 30}
    mass = {"aptitude": 62, "reasoning": 60, "technical": 55, "communication": 55, "hr": 55}
    top = {"aptitude": 90, "reasoning": 88, "technical": 92, "communication": 80, "hr": 82}
    assert best_tier(weak)[0] is None
    assert best_tier(mass)[0].key == "mass"
    assert best_tier(top)[0].key == "specialist"
    assert readiness_label(overall(top)).startswith("Placement ready")
    # a weak technical score blocks the digital tier even with a high overall
    lopsided = {"aptitude": 95, "reasoning": 95, "technical": 50, "communication": 90, "hr": 90}
    t, blockers = best_tier(lopsided)
    assert t.key == "mass" and any(b.startswith("technical") for b in blockers)


def test_package_in_tier_band_and_salary_table():
    tab = SalaryTable(ROOT / "models" / "salary_table.json")
    m = tab.market("Software Developer", "Bengaluru")
    assert 1 < m["p25"] < m["p50"] < m["p75"] < m["p90"] < 30
    pk = package({"aptitude": 75, "reasoning": 72, "technical": 78, "communication": 70, "hr": 72}, tab,
                 "Software Developer", "Bengaluru")
    assert pk.tier.key == "digital" and 6.0 <= pk.low < pk.high <= 7.5


def test_text_features_and_truncate():
    t = "i am going to the office. However, it was raining! I dont like that. " * 5
    f = text_features(t)
    assert f.shape == (len(FEATURE_NAMES),) and np.isfinite(f).all()
    assert len(truncate_words(t, 20).split()) <= 30


def test_feedback_flags_common_mistakes():
    scores = dict.fromkeys(("Overall", "Cohesion", "Syntax", "Vocabulary", "Phraseology", "Grammar", "Conventions"), 3.0)
    fb = feedback("i am gonna join ur company. it is good. i like it very much and recieve offer.", scores)
    tips = " ".join(fb.tips)
    assert "capital" in tips and "chat-style" in tips and "recieve" in fb.misspelled


def _fake_embed(texts):
    rng = np.random.default_rng(len(texts))
    v = rng.normal(size=(len(texts), 16))
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def test_hr_red_flags_cost_points():
    q = hr.BY_KEY["weakness"]
    good = ("My weakness was public speaking, so I joined a club and gave 8 talks in a year. "
            "I prepared each one and now I feel confident presenting to my team.")
    bad = "I don't have any weakness. I am a perfectionist."
    rg = hr.score_answer(q, good, _fake_embed, 70)
    rb = hr.score_answer(q, bad, _fake_embed, 70)
    assert rb.flags and rb.score < rg.score


def test_pdf_builds():
    from interviewready.pdf_report import ReportData, build_pdf

    d = ReportData(name="Test", track="Software Developer", city="Chennai",
                   scores={"aptitude": 70, "reasoning": 60, "technical": 65, "communication": 58, "hr": None},
                   levels={"aptitude": "Advanced"}, details={"aptitude": {"topics": {"Ages": (2, 3)}}},
                   overall=64, readiness="Almost ready", tier_name="Mass-recruiter roles", tier_examples="TCS",
                   blockers=["technical 65 → 65"], next_tier_name="Digital", package_low=3.9, package_high=4.4,
                   package_note="note", market={"p25": 2.5, "p50": 3.5, "p75": 5.0, "p90": 7.5},
                   comm_traits={"Overall": 3.2, "Cohesion": 3.0, "Syntax": 3.1, "Vocabulary": 3.3,
                                "Phraseology": 3.0, "Grammar": 2.9, "Conventions": 3.4},
                   plan=[("Day 1", "Revise ages")])
    pdf = build_pdf(d)
    assert pdf[:4] == b"%PDF" and len(pdf) > 20000
