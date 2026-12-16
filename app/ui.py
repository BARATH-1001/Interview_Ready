"""Shared look (Indigo Calm theme), cached resources and session state."""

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
# each round has its own two-colour gradient
PALETTE = {"aptitude": ("#F08C4A", "#E8A54B"), "reasoning": ("#7C6FF0", "#9D8CF5"), "technical": ("#3B9EDB", "#4FB6D6"),
           "communication": ("#22A57D", "#4CC29A"), "hr": ("#E0688A", "#EB8F7A")}


def cvars(k: str) -> str:
    c1, c2 = PALETTE[k]
    return f"--c1:{c1};--c2:{c2}"


BLURB = {
    "aptitude": "Percentages, profit & loss, time & work, speed, ratios, probability",
    "reasoning": "Series, coding-decoding, blood relations, directions, syllogisms, seating",
    "technical": "Python & SQL output (run for real), DSA, OOP, DBMS, OS, networks",
    "communication": "Grammar & vocabulary MCQs plus a written task scored by ML",
    "hr": "Tell me about yourself, strengths, weakness, STAR stories: scored with tips",
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap');
:root{
  --bg: light-dark(#F6F7FB,#0D1020); --surface: light-dark(#FFFFFF,#151933); --surface2: light-dark(#F1F2F8,#1C2140);
  --solid: var(--surface); --ink: light-dark(#151833,#ECEEFB); --muted: light-dark(#626783,#9CA2C2);
  --border: light-dark(#E6E8F1,#252B4D); --accent: light-dark(#4F46E5,#8B8CF8); --accent-soft: light-dark(#EEF0FF,#22264D);
  --saffron: light-dark(#E07A2E,#F2A15F); --royal: var(--accent); --green: light-dark(#16A34A,#4ADE80);
  --rose: light-dark(#DC2626,#F87171); --amber: light-dark(#B45309,#FBBF24); --pink: var(--accent);
  --cta: linear-gradient(135deg,#4F46E5 0%,#6D5BEF 100%);
  --shadow: 0 1px 2px light-dark(rgba(16,24,64,.05),rgba(0,0,0,.3)), 0 8px 24px -12px light-dark(rgba(16,24,64,.14),rgba(0,0,0,.55));
  --shadow-hi: 0 2px 4px light-dark(rgba(16,24,64,.05),rgba(0,0,0,.3)), 0 18px 36px -16px light-dark(rgba(16,24,64,.22),rgba(0,0,0,.7));
}
html, body, [class*="css"], .stMarkdown, p, li, label, input, textarea { font-family: 'Inter', sans-serif; }
h1, h2, h3, .display { font-family: 'Plus Jakarta Sans', sans-serif !important; letter-spacing: -.025em; }
.stApp { background: radial-gradient(1100px 420px at 50% -120px, light-dark(rgba(79,70,229,.07),rgba(99,102,241,.12)), transparent 70%), var(--bg) !important; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 3rem; max-width: 1160px; }
h3 { color: var(--ink); font-weight: 700; }
[data-testid="stSidebarHeader"] img { height: 2.6rem !important; max-width: 100%; }
[data-testid="stSidebar"] { background: linear-gradient(180deg,#171A3A 0%,#11142B 100%) !important; border-right: 1px solid rgba(255,255,255,.05); }
[data-testid="stSidebar"]::before { content:""; position:absolute; top:0; left:0; right:0; height:3px;
  background: linear-gradient(90deg,#6366F1,#8B5CF6,#14B8A6); opacity:.9; }
[data-testid="stSidebar"] * { color: #E3E5F5 !important; }
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] { border-radius: 10px; transition: background .15s; }
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover { background: rgba(255,255,255,.05); }
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] { background: rgba(129,140,248,.16); box-shadow: inset 3px 0 0 #818CF8; }
[data-testid="stSidebar"] input, [data-testid="stSidebar"] [data-baseweb="select"] > div {
  background: rgba(255,255,255,.05) !important; border-color: rgba(255,255,255,.10) !important; }
[data-testid="stSidebar"] [data-testid="stProgressBarTrack"] { background: rgba(255,255,255,.10) !important; }
[data-testid="stSidebar"] [data-testid="stProgressBarTrack"] > div { background: linear-gradient(90deg,#818CF8,#2DD4BF) !important; }
.hero h1 { font-size: 2.75rem; line-height: 1.1; margin: .2rem 0 .7rem; color: var(--ink); font-weight: 800; }
.grad { background: linear-gradient(90deg, light-dark(#4F46E5,#A5B4FC), light-dark(#0D9488,#5EEAD4));
  -webkit-background-clip: text; background-clip: text; color: transparent; }
.eyebrow { display:inline-block; font-size:.72rem; font-weight:700; letter-spacing:.14em; text-transform: uppercase; color: var(--accent); }
.lead { color: var(--muted); font-size: 1.04rem; line-height:1.6; max-width: 660px; }
.card { background: var(--surface); border:1px solid var(--border); border-radius: 16px; padding: 1.1rem 1.2rem;
  box-shadow: var(--shadow); height: 100%; position: relative; }
.card.glow { border-color: light-dark(#DCDDF7,#2E3466); }
.round { overflow:hidden; min-height: 252px; padding: 1.15rem 1rem !important; transition: transform .2s ease, box-shadow .2s ease, border-color .2s; }
.round:hover { transform: translateY(-3px); box-shadow: var(--shadow-hi); border-color: color-mix(in srgb, var(--c1) 45%, var(--border)); }
.round .ico { width:42px; height:42px; border-radius:12px; display:grid; place-items:center; font-size:1.25rem;
  background: color-mix(in srgb, var(--c1) 14%, transparent); border: 1px solid color-mix(in srgb, var(--c1) 25%, transparent); }
.round h4 { margin:.75rem 0 .3rem; font-family:'Plus Jakarta Sans'; font-weight:700; font-size:clamp(.82rem,1vw,1.02rem);
  white-space:nowrap; color: var(--ink); }
.round p { color: var(--muted); font-size:.85rem; line-height:1.45; margin:0; min-height: 2.6rem; }
.round .bar { position:absolute; left:0; right:0; top:0; height:3px; background: linear-gradient(90deg,var(--c1),var(--c2)); }
.mini { text-align:center; overflow:hidden; }
.mini::before { content:""; position:absolute; left:0; right:0; top:0; height:3px; background: linear-gradient(90deg,var(--c1),var(--c2)); }
.mini .t { font-weight:700; font-size:.86rem; color: var(--ink); }
.pill { display:inline-block; padding:.2rem .62rem; border-radius:999px; font-size:.74rem; font-weight:600;
  background: var(--surface2); color: var(--ink); margin: 0 .25rem .25rem 0; border:1px solid var(--border); }
.pill.round-pill { background: color-mix(in srgb, var(--c1) 13%, transparent); color: light-dark(color-mix(in srgb, var(--c1) 80%, #000), var(--c1));
  border: 1px solid color-mix(in srgb, var(--c1) 28%, transparent); }
.pill.ok { background: color-mix(in srgb, var(--green) 13%, transparent); color: var(--green); border-color: transparent; }
.pill.bad { background: color-mix(in srgb, var(--rose) 13%, transparent); color: var(--rose); border-color: transparent; }
.pill.warn { background: color-mix(in srgb, var(--amber) 15%, transparent); color: var(--amber); border-color: transparent; }
.qcard { background: var(--surface); border:1px solid var(--border); border-radius: 18px; padding: 1.3rem 1.4rem .7rem; box-shadow: var(--shadow); }
.qmeta { display:flex; gap:.4rem; flex-wrap:wrap; margin-bottom:.55rem; }
.qtext { font-size: 1.12rem; font-weight: 600; color: var(--ink); white-space: pre-line; line-height:1.55; }
.verdict { border-radius: 14px; padding: .85rem 1rem; margin-top:.6rem; color: var(--ink); }
.verdict.ok { background: color-mix(in srgb, var(--green) 10%, var(--surface)); border:1px solid color-mix(in srgb, var(--green) 30%, transparent); }
.verdict.bad { background: color-mix(in srgb, var(--rose) 8%, var(--surface)); border:1px solid color-mix(in srgb, var(--rose) 28%, transparent); }
.stat .n { font-family:'Plus Jakarta Sans'; font-size:1.9rem; font-weight:800; line-height:1.1; color: var(--ink); }
.stat .l { color: var(--muted); font-size:.8rem; }
.money { font-family:'Plus Jakarta Sans'; font-weight:800; font-size:2.2rem; line-height:1.1; color: var(--accent); }
.steps { display:flex; gap:.5rem; margin:.4rem 0 1rem; flex-wrap:wrap; }
.steps > div { flex:1; min-width:120px; padding:.55rem .75rem; border-radius:12px; background: var(--surface);
  border:1px solid var(--border); font-size:.8rem; color: var(--muted); }
.steps > div.on { border-color: var(--accent); color: var(--ink); font-weight:600; background: var(--accent-soft); }
.steps > div.done { color: var(--green); }
.stButton > button[kind^="primary"], .stDownloadButton > button[kind^="primary"], .stFormSubmitButton > button[kind^="primary"] {
  background: var(--cta); border:0; color:#fff !important; font-weight:600; border-radius:12px;
  box-shadow: 0 6px 16px -8px rgba(79,70,229,.7); transition: transform .15s, box-shadow .15s, filter .15s; }
.stButton > button[kind^="primary"]:hover, .stDownloadButton > button[kind^="primary"]:hover, .stFormSubmitButton > button[kind^="primary"]:hover {
  transform: translateY(-1px); filter: brightness(1.06); box-shadow: 0 10px 22px -10px rgba(79,70,229,.8); }
.stButton > button[kind^="secondary"], .stDownloadButton > button[kind^="secondary"] { border-radius: 12px; font-weight: 600;
  background: var(--surface); border:1px solid var(--border); color: var(--ink); }
.stButton > button[kind^="secondary"]:hover { border-color: var(--accent); color: var(--accent); }
[data-testid="stButtonGroup"] [role="radio"] { background: var(--surface) !important; border-color: var(--border) !important; }
[data-testid="stButtonGroup"] [role="radio"]:hover { border-color: var(--accent) !important; }
[data-testid="stButtonGroup"] [role="radio"][aria-checked="true"] { background: var(--accent-soft) !important; border-color: var(--accent) !important; }
[data-testid="stButtonGroup"] [role="radio"][aria-checked="true"] * { color: var(--accent) !important; font-weight: 600; }
[data-testid="stElementContainer"]:has(> [data-testid="stRadio"]), [data-testid="stRadio"] { width: 100% !important; }
[data-testid="stRadio"] [role="radiogroup"] { width: 100%; gap: .5rem; } [data-testid="stRadio"] [role="radiogroup"] > div { width: 100%; }
[data-testid="stRadio"] [role="radiogroup"] > div > label { background: var(--surface); border:1px solid var(--border); border-radius: 12px;
  padding:.65rem .9rem; margin: 0; width:100%; max-width: 100%; transition: border-color .15s, background .15s; }
[data-testid="stRadio"] [role="radiogroup"] > div > label:hover { border-color: color-mix(in srgb, var(--accent) 55%, var(--border)); }
[data-testid="stRadio"] [role="radiogroup"] > div > label:has(input:checked) { border-color: var(--accent); background: var(--accent-soft); }
[data-testid="stTextArea"] textarea, [data-testid="stTextInput"] input { border-radius: 12px; }
[data-testid="stCode"] { border-radius: 12px; }
.tierline { display:flex; gap:.5rem; margin-top:.3rem; }
.tierline > div { flex:1; border-radius:12px; padding:.6rem .8rem; border:1px dashed var(--border); color: var(--muted); font-size:.8rem; background: var(--surface); }
.tierline > div.hit { border:1px solid color-mix(in srgb, var(--green) 45%, transparent); color: var(--ink); background: color-mix(in srgb, var(--green) 8%, var(--surface)); }
.tierline b { display:block; font-family:'Plus Jakarta Sans'; font-size:.92rem; }
/* smaller screens: let column rows wrap instead of squeezing */
@media (max-width: 1180px) {
  [data-testid="stMain"] [data-testid="stHorizontalBlock"] { flex-wrap: wrap; row-gap: 1rem; }
  [data-testid="stMain"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width: 190px; flex: 1 1 190px; }
  .round { min-height: 0; } .round p { min-height: 0; }
  .tierline { flex-wrap: wrap; } .tierline > div { min-width: 180px; }
  .hero h1 { font-size: 2.2rem; }
}
</style>
"""


def theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


_RING = {"g": ("#16A34A", "#2DD4BF"), "b": ("#4F46E5", "#818CF8"), "a": ("#E08A2E", "#F2B45F"), "r": ("#E0525B", "#F08A7E")}
_ring_id = [0]


def ring(score: int | None, size: int = 120, label: str = "", colors: tuple[str, str] | None = None) -> str:
    s = 0 if score is None else int(score)
    band = "g" if s >= 70 else "b" if s >= 55 else "a" if s >= 40 else "r"
    c1, c2 = colors or _RING[band]
    _ring_id[0] += 1
    gid = f"rg{_ring_id[0]}"
    r = 42
    c = 2 * 3.14159 * r
    txt = "—" if score is None else str(s)
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 100 100">'
            f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
            f'<circle cx="50" cy="50" r="{r}" style="fill:none;stroke:var(--surface2);stroke-width:9"/>'
            f'<circle cx="50" cy="50" r="{r}" style="fill:none;stroke:url(#{gid});stroke-width:9;stroke-linecap:round" '
            f'stroke-dasharray="{c * s / 100:.1f} {c:.1f}" transform="rotate(-90 50 50)"/>'
            f'<text x="50" y="52" text-anchor="middle" dominant-baseline="middle" '
            f'style="font:800 24px Plus Jakarta Sans, sans-serif;fill:var(--ink)">{txt}</text>'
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
