"""Shared look (Tiranga Pro theme), cached resources and session state."""

from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from interviewready import aptitude, reasoning, technical, verbal  # noqa: E402
from interviewready.adaptive import Tracker, level_name  # noqa: E402
from interviewready.bank import ROUNDS  # noqa: E402
from interviewready.readiness import SalaryTable  # noqa: E402

MODELS = ROOT / "models"
GEN = {"aptitude": aptitude, "reasoning": reasoning, "technical": technical, "communication": verbal}
ICONS = {"aptitude": "🧮", "reasoning": "🧩", "technical": "💻", "communication": "🗣️", "hr": "🤝"}
BLURB = {
    "aptitude": "Percentages, profit & loss, time & work, speed, ratios, probability",
    "reasoning": "Series, coding-decoding, blood relations, directions, syllogisms, seating",
    "technical": "Python & SQL output (run for real), DSA, OOP, DBMS, OS, networks",
    "communication": "Grammar & vocabulary MCQs plus a written task scored by ML",
    "hr": "Tell me about yourself, strengths, weakness, STAR stories: scored with tips",
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap');
:root{
  --bg: light-dark(#FFFBF6,#0B0F24); --surface: light-dark(#FFFFFF,#131A3A); --surface2: light-dark(#F6F3FB,#1A2249);
  --ink: light-dark(#1A1D33,#EEF0FF); --muted: light-dark(#646A86,#A4AACB); --border: light-dark(#ECE6F2,#262F5C);
  --saffron:#FF7A1A; --royal: light-dark(#3B4FE0,#8796FF); --green: light-dark(#12A150,#3DDC84);
  --rose: light-dark(#E5484D,#FF7B80); --amber: light-dark(#D97706,#FBBF24); --navy:#141B4D;
  --shadow: 0 1px 2px rgba(20,27,77,.06), 0 8px 24px -12px rgba(20,27,77,.18);
}
html, body, [class*="css"], .stMarkdown, p, li, label, input, textarea { font-family: 'Inter', sans-serif; }
h1, h2, h3, .display { font-family: 'Sora', sans-serif !important; letter-spacing: -.02em; }
.stApp { background: var(--bg); }
.block-container { padding-top: 3rem; max-width: 1180px; }
[data-testid="stSidebarHeader"] img { height: 2.6rem !important; max-width: 100%; }
[data-testid="stSidebar"] { background: linear-gradient(180deg,#141B4D 0%,#0B0F2E 100%); border-right: 0; }
[data-testid="stSidebar"]::before { content:""; position:absolute; top:0; left:0; right:0; height:5px;
  background: linear-gradient(90deg,#FF7A1A 0 33%,#FFFFFF 33% 66%,#12A150 66%); }
[data-testid="stSidebar"] * { color: #E6E8FF !important; }
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] { background: rgba(255,122,26,.18); border-radius: 10px; }
[data-testid="stSidebar"] input, [data-testid="stSidebar"] [data-baseweb="select"] > div { background: rgba(255,255,255,.08) !important; border-color: rgba(255,255,255,.15) !important; }
.brand { display:flex; gap:.6rem; align-items:center; margin:.2rem 0 1rem; }
.brand .logo { width:40px; height:40px; border-radius:12px; display:grid; place-items:center; font-weight:800;
  font-family:'Sora'; color:#fff; background: conic-gradient(from 210deg,#FF7A1A,#3B4FE0,#12A150,#FF7A1A); }
.brand b { font-family:'Sora'; font-size:1.15rem; } .brand small { display:block; opacity:.7; font-size:.75rem; }
.hero h1 { font-size: 2.7rem; line-height: 1.08; margin: .2rem 0 .6rem; color: var(--ink); }
.grad { background: linear-gradient(92deg,#FF7A1A 0%,#E5484D 35%,#3B4FE0 70%,#12A150 100%);
  -webkit-background-clip: text; background-clip: text; color: transparent; }
.eyebrow { font-size:.74rem; font-weight:700; letter-spacing:.14em; color: var(--saffron); text-transform: uppercase; }
.lead { color: var(--muted); font-size: 1.05rem; max-width: 640px; }
.card { background: var(--surface); border:1px solid var(--border); border-radius: 18px; padding: 1.1rem 1.2rem;
  box-shadow: var(--shadow); height: 100%; }
.round { position:relative; overflow:hidden; }
.round { min-height: 252px; } .round .ico { font-size:1.6rem; } .round h4 { margin:.45rem 0 .3rem; font-family:'Sora'; font-size:1rem; white-space:nowrap; color: var(--ink); }
.round p { color: var(--muted); font-size:.86rem; margin:0; min-height: 2.6rem; }
.round .bar { position:absolute; left:0; top:0; bottom:0; width:5px; }
.pill { display:inline-block; padding:.18rem .6rem; border-radius:999px; font-size:.75rem; font-weight:600;
  background: var(--surface2); color: var(--ink); margin: 0 .25rem .25rem 0; border:1px solid var(--border); }
.pill.ok { background: color-mix(in srgb, var(--green) 14%, transparent); color: var(--green); border-color: transparent; }
.pill.bad { background: color-mix(in srgb, var(--rose) 14%, transparent); color: var(--rose); border-color: transparent; }
.pill.warn { background: color-mix(in srgb, var(--amber) 16%, transparent); color: var(--amber); border-color: transparent; }
.qcard { background: var(--surface); border:1px solid var(--border); border-radius: 20px; padding: 1.3rem 1.4rem .6rem;
  box-shadow: var(--shadow); }
.qmeta { display:flex; gap:.4rem; flex-wrap:wrap; margin-bottom:.5rem; }
.qtext { font-size: 1.12rem; font-weight: 600; color: var(--ink); white-space: pre-line; line-height:1.5; }
.verdict { border-radius: 14px; padding: .8rem 1rem; margin-top:.6rem; }
.verdict.ok { background: color-mix(in srgb, var(--green) 12%, transparent); border:1px solid color-mix(in srgb, var(--green) 35%, transparent); }
.verdict.bad { background: color-mix(in srgb, var(--rose) 10%, transparent); border:1px solid color-mix(in srgb, var(--rose) 35%, transparent); }
.stat { text-align:left; } .stat .n { font-family:'Sora'; font-size:1.8rem; font-weight:800; color: var(--ink); line-height:1.1; }
.stat .l { color: var(--muted); font-size:.8rem; }
.money { font-family:'Sora'; font-weight:800; font-size:2.2rem; color: var(--saffron); line-height:1.1; }
.steps { display:flex; gap:.5rem; margin:.4rem 0 1rem; flex-wrap:wrap; }
.steps > div { flex:1; min-width:120px; padding:.55rem .7rem; border-radius:12px; background: var(--surface2);
  border:1px solid var(--border); font-size:.8rem; color: var(--muted); }
.steps > div.on { background: color-mix(in srgb, var(--saffron) 14%, transparent); color: var(--ink); border-color: var(--saffron); font-weight:600; }
.steps > div.done { color: var(--green); }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
  background: linear-gradient(92deg,#FF7A1A,#F0592A); border:0; color:#fff; font-weight:600; border-radius:12px;
  box-shadow: 0 8px 20px -10px rgba(255,122,26,.8); }
.stButton > button, .stDownloadButton > button { border-radius: 12px; font-weight: 600; }
[data-testid="stElementContainer"]:has(> [data-testid="stRadio"]), [data-testid="stRadio"] { width: 100% !important; }
[data-testid="stRadio"] [role="radiogroup"] { width: 100%; gap: .45rem; } [data-testid="stRadio"] [role="radiogroup"] > div { width: 100%; }
[data-testid="stRadio"] [role="radiogroup"] > div > label { background: var(--surface2); border:1px solid var(--border); border-radius: 12px;
  padding:.6rem .85rem; margin: 0; width:100%; max-width: 100%; }
[data-testid="stRadio"] [role="radiogroup"] > div > label:hover { border-color: var(--royal); }
[data-testid="stRadio"] [role="radiogroup"] > div > label:has(input:checked) { border-color: var(--saffron);
  background: color-mix(in srgb, var(--saffron) 12%, transparent); }
[data-testid="stCode"] { border-radius: 12px; }
.tierline { display:flex; gap:.5rem; margin-top:.3rem; }
.tierline > div { flex:1; border-radius:12px; padding:.6rem .7rem; border:1px dashed var(--border); color: var(--muted); font-size:.8rem; }
.tierline > div.hit { border:1px solid var(--green); color: var(--ink); background: color-mix(in srgb, var(--green) 10%, transparent); }
.tierline b { display:block; font-family:'Sora'; font-size:.92rem; }
</style>
"""


def theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def ring(score: int | None, size: int = 120, label: str = "") -> str:
    s = 0 if score is None else int(score)
    col = "var(--green)" if s >= 70 else "var(--royal)" if s >= 55 else "var(--amber)" if s >= 40 else "var(--rose)"
    r = 42
    c = 2 * 3.14159 * r
    txt = "—" if score is None else str(s)
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 100 100">'
            f'<circle cx="50" cy="50" r="{r}" style="fill:none;stroke:var(--surface2);stroke-width:9"/>'
            f'<circle cx="50" cy="50" r="{r}" style="fill:none;stroke:{col};stroke-width:9;stroke-linecap:round" '
            f'stroke-dasharray="{c * s / 100:.1f} {c:.1f}" transform="rotate(-90 50 50)"/>'
            f'<text x="50" y="52" text-anchor="middle" dominant-baseline="middle" '
            f'style="font:800 24px Sora, sans-serif;fill:var(--ink)">{txt}</text>'
            f'<text x="50" y="70" text-anchor="middle" style="font:500 8px Inter;fill:var(--muted)">{label}</text>'
            "</svg>")


# ----------------------------------------------------------------- resources

@st.cache_resource(show_spinner="Loading the language model (first time only)…")
def embedder():
    from sentence_transformers import SentenceTransformer

    m = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
    m.max_seq_length = 256
    return m


def embed(texts: list[str]):
    return embedder().encode(texts, normalize_embeddings=True, show_progress_bar=False)


@st.cache_resource
def comm_model():
    import joblib

    return joblib.load(MODELS / "comm_model.joblib")


@st.cache_resource
def salary_table() -> SalaryTable:
    return SalaryTable(MODELS / "salary_table.json")


@st.cache_data
def metrics() -> dict:
    p = ROOT / "reports" / "metrics.json"
    return json.loads(p.read_text()) if p.exists() else {}


def score_writing(text: str):
    from interviewready.communication import TRAITS, feedback, text_features

    m = comm_model()
    pred = m.predict(embed([text]), text_features(text)[None, :])[0]
    scores = {t: float(round(v, 2)) for t, v in zip(TRAITS, pred, strict=True)}
    return feedback(text, scores)


# ----------------------------------------------------------------- state

def state():
    ss = st.session_state
    ss.setdefault("profile", {"name": "", "track": "Software Developer", "city": "Bengaluru"})
    ss.setdefault("trackers", {k: Tracker() for k in GEN})
    ss.setdefault("writing", [])  # (prompt key, Feedback)
    ss.setdefault("hr", [])  # (question key, HRResult)
    ss.setdefault("q", {})  # round -> current question dict
    ss.setdefault("rng", random.Random(int(time.time())))
    return ss


def round_scores() -> dict:
    ss = state()
    out = {}
    for k in ("aptitude", "reasoning", "technical"):
        t = ss.trackers[k]
        out[k] = t.score if len(t.answers) >= 3 else None
    vt = ss.trackers["communication"]
    parts = []
    if len(vt.answers) >= 3:
        parts.append(vt.score)
    if ss.writing:
        parts.append(round(sum(f.score100 for _, f in ss.writing) / len(ss.writing)))
    out["communication"] = round(sum(parts) / len(parts)) if parts else None
    out["hr"] = round(sum(r.score for _, r in ss.hr) / len(ss.hr)) if ss.hr else None
    return out


def round_levels(scores: dict) -> dict:
    return {k: level_name(v) for k, v in scores.items() if v is not None}


def sidebar() -> None:
    ss = state()
    st.logo(str(ROOT / "app" / "assets" / "logo.svg"), size="large", icon_image=str(ROOT / "app" / "assets" / "mark.svg"))
    with st.sidebar:
        p = ss.profile
        p["name"] = st.text_input("Your name (for the report)", p["name"], placeholder="e.g. Priya")
        tab = salary_table()
        p["track"] = st.selectbox("Role you are aiming for", tab.tracks,
                                  index=tab.tracks.index(p["track"]) if p["track"] in tab.tracks else 0)
        p["city"] = st.selectbox("Preferred city", tab.cities,
                                 index=tab.cities.index(p["city"]) if p["city"] in tab.cities else 0)
        sc = round_scores()
        done = sum(v is not None for v in sc.values())
        st.progress(done / 5, text=f"{done} of 5 rounds scored")
        st.caption("Light / dark: ⋮ menu → Settings. Nothing you type is stored after you close the tab.")


ROUND_NAMES = ROUNDS
SHORT = {"aptitude": "Aptitude", "reasoning": "Reasoning", "technical": "Technical",
         "communication": "Communication", "hr": "HR interview"}
