"""Smoke tests: every page renders without errors (Streamlit AppTest, no browser)."""

import random
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from interviewready.adaptive import Tracker

APP = Path(__file__).resolve().parents[1] / "app"


def _page(name: str) -> AppTest:
    at = AppTest.from_file(str(APP / "app.py"), default_timeout=60)
    at.switch_page(f"views/{name}.py")
    return at


@pytest.mark.parametrize("page", ["home", "practice", "mock", "about"])
def test_page_renders(page):
    at = _page(page)
    at.run()
    assert not at.exception, at.exception


def test_practice_answer_flow():
    at = _page("practice")
    at.run()
    radio = at.radio[0]
    radio.set_value(radio.options[0]).run()
    at.button(key=[b.key for b in at.button if b.key and b.key.endswith("_go")][0]).click().run()
    assert not at.exception
    tr = at.session_state["trackers"]["aptitude"]
    assert len(tr.answers) == 1


def test_report_with_scores():
    at = _page("report")
    rng = random.Random(0)
    trackers = {}
    for rk in ("aptitude", "reasoning", "technical", "communication"):
        t = Tracker()
        for _ in range(8):
            t.add(rng.choice([1, 2, 3]), "Ages" if rk == "aptitude" else "Number series", rng.random() < 0.7, 30)
        trackers[rk] = t
    at.session_state["trackers"] = trackers
    at.run()
    assert not at.exception, at.exception
    assert any("LPA" in m.value for m in at.markdown)
