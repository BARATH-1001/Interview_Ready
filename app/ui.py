"""Shared look (Prism theme), cached resources and session state."""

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
PALETTE = {"aptitude": ("#F97316", "#EC4899"), "reasoning": ("#8B5CF6", "#6366F1"), "technical": ("#06B6D4", "#3B82F6"),
           "communication": ("#10B981", "#84CC16"), "hr": ("#F43F5E", "#F59E0B")}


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
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap');
:root{
  --bg: light-dark(#FBF9FF,#060818); --surface: light-dark(rgba(255,255,255,.78),rgba(22,20,52,.62));
  --surface2: light-dark(#F3EFFE,rgba(255,255,255,.06)); --solid: light-dark(#FFFFFF,#12122E);
  --ink: light-dark(#191736,#F4F2FF); --muted: light-dark(#5F5B7E,#ADA9D6); --border: light-dark(rgba(124,58,237,.14),rgba(167,139,250,.16));
  --saffron: light-dark(#EA580C,#FB923C); --royal: light-dark(#6D28D9,#A78BFA); --green: light-dark(#059669,#34D399);
  --rose: light-dark(#E11D48,#FB7185); --amber: light-dark(#D97706,#FBBF24); --pink: light-dark(#DB2777,#F472B6);
  --cyan: light-dark(#0891B2,#22D3EE);
  --prism: linear-gradient(100deg,#F97316 0%,#EC4899 28%,#8B5CF6 55%,#06B6D4 80%,#10B981 100%);
  --cta: linear-gradient(100deg,#F97316 0%,#EC4899 50%,#8B5CF6 100%);
  --shadow: 0 1px 2px rgba(40,10,90,.06), 0 18px 40px -22px light-dark(rgba(109,40,217,.35),rgba(0,0,0,.8));
}
html, body, [class*="css"], .stMarkdown, p, li, label, input, textarea { font-family: 'Inter', sans-serif; }
h1, h2, h3, .display { font-family: 'Sora', sans-serif !important; letter-spacing: -.02em; }
.stApp { background:
  radial-gradient(900px 520px at 8% -8%, light-dark(rgba(236,72,153,.13),rgba(236,72,153,.20)), transparent 60%),
  radial-gradient(800px 520px at 100% 0%, light-dark(rgba(139,92,246,.14),rgba(99,102,241,.26)), transparent 60%),
  radial-gradient(900px 600px at 85% 105%, light-dark(rgba(6,182,212,.12),rgba(6,182,212,.16)), transparent 60%),
  radial-gradient(700px 500px at 20% 100%, light-dark(rgba(249,115,22,.10),rgba(249,115,22,.12)), transparent 60%),
  var(--bg) !important; background-attachment: fixed !important; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 3rem; max-width: 1180px; }
h3 { color: var(--ink); }
[data-testid="stSidebarHeader"] img { height: 2.6rem !important; max-width: 100%; }
[data-testid="stSidebar"] { background:
  radial-gradient(420px 300px at 0% 0%, rgba(236,72,153,.35), transparent 70%),
  radial-gradient(420px 360px at 100% 100%, rgba(6,182,212,.28), transparent 70%),
  linear-gradient(170deg,#24104F 0%,#1A1550 45%,#0C1A45 100%) !important; border-right: 0; }
[data-testid="stSidebar"]::before { content:""; position:absolute; top:0; left:0; right:0; height:4px; background: var(--prism); }
[data-testid="stSidebar"] * { color: #EDEBFF !important; }
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] { border-radius: 12px; transition: background .2s; }
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover { background: rgba(255,255,255,.07); }
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
  background: linear-gradient(90deg,rgba(236,72,153,.40),rgba(139,92,246,.28)); box-shadow: inset 3px 0 0 #F472B6; }
[data-testid="stSidebar"] input, [data-testid="stSidebar"] [data-baseweb="select"] > div {
  background: rgba(255,255,255,.08) !important; border-color: rgba(255,255,255,.16) !important; }
[data-testid="stSidebar"] [data-testid="stProgressBarTrack"] { background: rgba(255,255,255,.12) !important; }
[data-testid="stSidebar"] [data-testid="stProgressBarTrack"] > div { background: var(--prism) !important; }
.hero h1 { font-size: 2.8rem; line-height: 1.08; margin: .2rem 0 .6rem; color: var(--ink); }
@keyframes flow { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
.grad { background: linear-gradient(100deg,#F97316,#EC4899,#8B5CF6,#06B6D4,#10B981,#F97316); background-size: 300% 100%;
  -webkit-background-clip: text; background-clip: text; color: transparent; animation: flow 9s ease-in-out infinite; }
.eyebrow { display:inline-block; font-size:.72rem; font-weight:800; letter-spacing:.16em; text-transform: uppercase;
  background: var(--cta); -webkit-background-clip: text; background-clip: text; color: transparent; }
.lead { color: var(--muted); font-size: 1.05rem; max-width: 660px; }
.card { background: var(--surface); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
  border:1px solid var(--border); border-radius: 20px; padding: 1.1rem 1.2rem; box-shadow: var(--shadow); height: 100%;
  position: relative; }
.card.glow { border: 1px solid transparent;
  background: linear-gradient(var(--solid),var(--solid)) padding-box, var(--prism) border-box; }
.round { position:relative; overflow:hidden; min-height: 256px; padding: 1.1rem .85rem !important; transition: transform .25s ease, box-shadow .25s ease;
  border: 1px solid transparent !important;
  background: linear-gradient(var(--solid),var(--solid)) padding-box,
              linear-gradient(150deg, color-mix(in srgb,var(--c1) 70%, transparent), var(--border) 45%, color-mix(in srgb,var(--c2) 60%, transparent)) border-box !important; }
.round::after { content:""; position:absolute; width:180px; height:180px; right:-70px; top:-70px; border-radius:50%;
  background: radial-gradient(circle, color-mix(in srgb,var(--c1) 45%, transparent), transparent 70%); pointer-events:none; }
.round:hover { transform: translateY(-4px); box-shadow: 0 22px 44px -22px color-mix(in srgb,var(--c1) 80%, transparent); }
.round .ico { width:44px; height:44px; border-radius:14px; display:grid; place-items:center; font-size:1.35rem;
  background: linear-gradient(135deg,var(--c1),var(--c2)); box-shadow: 0 8px 18px -8px var(--c1); }
.round h4 { margin:.7rem 0 .3rem; font-family:'Sora'; font-size:clamp(.8rem,.98vw,1.05rem); white-space:nowrap; letter-spacing:-.01em; padding-right:2px;
  background: linear-gradient(90deg,var(--c1),var(--c2)); -webkit-background-clip:text; background-clip:text; color:transparent; }
.round p { color: var(--muted); font-size:.86rem; margin:0; min-height: 2.6rem; }
.round .bar { position:absolute; left:0; right:0; top:0; height:4px; background: linear-gradient(90deg,var(--c1),var(--c2)); }
.mini { text-align:center; overflow:hidden; }
.mini::before { content:""; position:absolute; left:0; right:0; top:0; height:4px; background: linear-gradient(90deg,var(--c1),var(--c2)); }
.mini .t { font-weight:700; font-size:.86rem; background: linear-gradient(90deg,var(--c1),var(--c2));
  -webkit-background-clip:text; background-clip:text; color:transparent; }
.pill { display:inline-block; padding:.2rem .65rem; border-radius:999px; font-size:.75rem; font-weight:600;
  background: var(--surface2); color: var(--ink); margin: 0 .25rem .25rem 0; border:1px solid var(--border); }
.pill.round-pill { background: linear-gradient(90deg,var(--c1),var(--c2)); color:#fff; border:0; }
.pill.ok { background: color-mix(in srgb, var(--green) 16%, transparent); color: var(--green); border-color: transparent; }
.pill.bad { background: color-mix(in srgb, var(--rose) 16%, transparent); color: var(--rose); border-color: transparent; }
.pill.warn { background: color-mix(in srgb, var(--amber) 18%, transparent); color: var(--amber); border-color: transparent; }
.qcard { position:relative; overflow:hidden; border-radius: 22px; padding: 1.35rem 1.45rem .7rem; box-shadow: var(--shadow);
  border: 1px solid transparent; background: linear-gradient(var(--solid),var(--solid)) padding-box, var(--prism) border-box; }
.qcard::after { content:""; position:absolute; inset:auto -60px -90px auto; width:220px; height:220px; border-radius:50%;
  background: radial-gradient(circle, light-dark(rgba(236,72,153,.10),rgba(139,92,246,.22)), transparent 70%); pointer-events:none; }
.qmeta { display:flex; gap:.4rem; flex-wrap:wrap; margin-bottom:.5rem; }
.qtext { font-size: 1.14rem; font-weight: 600; color: var(--ink); white-space: pre-line; line-height:1.5; }
.verdict { border-radius: 14px; padding: .8rem 1rem; margin-top:.6rem; }
.verdict.ok { background: color-mix(in srgb, var(--green) 14%, transparent); border:1px solid color-mix(in srgb, var(--green) 40%, transparent); }
.verdict.bad { background: color-mix(in srgb, var(--rose) 12%, transparent); border:1px solid color-mix(in srgb, var(--rose) 40%, transparent); }
.stat .n { font-family:'Sora'; font-size:2rem; font-weight:800; line-height:1.1;
  background: var(--cta); -webkit-background-clip:text; background-clip:text; color:transparent; }
.stat .l { color: var(--muted); font-size:.8rem; }
.money { font-family:'Sora'; font-weight:800; font-size:2.3rem; line-height:1.1;
  background: linear-gradient(90deg,#F97316,#EC4899); -webkit-background-clip:text; background-clip:text; color:transparent; }
.steps { display:flex; gap:.5rem; margin:.4rem 0 1rem; flex-wrap:wrap; }
.steps > div { flex:1; min-width:120px; padding:.55rem .7rem; border-radius:14px; background: var(--surface);
  border:1px solid var(--border); font-size:.8rem; color: var(--muted); }
.steps > div.on { border: 1px solid transparent; color: var(--ink); font-weight:600;
  background: linear-gradient(var(--solid),var(--solid)) padding-box, var(--cta) border-box; box-shadow: 0 10px 24px -14px #EC4899; }
.steps > div.done { color: var(--green); background: color-mix(in srgb, var(--green) 10%, transparent); }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
  background: var(--cta); background-size: 160% 100%; border:0; color:#fff !important; font-weight:700; border-radius:14px;
  box-shadow: 0 10px 26px -12px rgba(236,72,153,.9); transition: background-position .35s, transform .2s, box-shadow .2s; }
.stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover {
  background-position: 100% 0; transform: translateY(-1px); box-shadow: 0 14px 30px -12px rgba(139,92,246,.9); }
.stButton > button[kind="secondary"], .stDownloadButton > button[kind="secondary"] { border-radius: 14px; font-weight: 600;
  background: var(--surface); border:1px solid var(--border); color: var(--ink); }
.stButton > button[kind="secondary"]:hover { border-color: var(--pink); color: var(--pink); }
[data-testid="stButtonGroup"] [role="radio"] { background: var(--surface) !important; border-color: var(--border) !important; transition: transform .15s; }
[data-testid="stButtonGroup"] [role="radio"]:hover { border-color: var(--pink) !important; }
[data-testid="stButtonGroup"] [role="radio"][aria-checked="true"] { background: var(--cta) !important; border-color: transparent !important;
  box-shadow: 0 8px 20px -10px rgba(236,72,153,.9); }
[data-testid="stButtonGroup"] [role="radio"][aria-checked="true"] * { color: #fff !important; }
[data-testid="stElementContainer"]:has(> [data-testid="stRadio"]), [data-testid="stRadio"] { width: 100% !important; }
[data-testid="stRadio"] [role="radiogroup"] { width: 100%; gap: .5rem; } [data-testid="stRadio"] [role="radiogroup"] > div { width: 100%; }
[data-testid="stRadio"] [role="radiogroup"] > div > label { background: var(--surface); border:1px solid var(--border); border-radius: 14px;
  padding:.65rem .9rem; margin: 0; width:100%; max-width: 100%; transition: border-color .15s, transform .15s; }
[data-testid="stRadio"] [role="radiogroup"] > div > label:hover { border-color: var(--royal); transform: translateX(2px); }
[data-testid="stRadio"] [role="radiogroup"] > div > label:has(input:checked) { border: 1px solid transparent;
  background: linear-gradient(light-dark(#FFF5FA,#221338),light-dark(#FFF5FA,#221338)) padding-box, var(--cta) border-box; }
[data-testid="stTextArea"] textarea, [data-testid="stTextInput"] input { border-radius: 14px; }
[data-testid="stCode"] { border-radius: 14px; }
.tierline { display:flex; gap:.5rem; margin-top:.3rem; }
.tierline > div { flex:1; border-radius:14px; padding:.6rem .8rem; border:1px dashed var(--border); color: var(--muted); font-size:.8rem; background: var(--surface); }
.tierline > div.hit { border:1px solid transparent; color: var(--ink);
  background: linear-gradient(var(--solid),var(--solid)) padding-box, linear-gradient(90deg,#10B981,#06B6D4) border-box; }
.tierline b { display:block; font-family:'Sora'; font-size:.92rem; }
</style>
"""


def theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


_RING = {"g": ("#10B981", "#06B6D4"), "b": ("#8B5CF6", "#06B6D4"), "a": ("#F59E0B", "#F97316"), "r": ("#F43F5E", "#EC4899")}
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
