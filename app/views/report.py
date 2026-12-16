import html

import streamlit as st

from interviewready import hr as hrmod
from interviewready.communication import TRAITS
from interviewready.pdf_report import ReportData, build_pdf
from interviewready.readiness import (
    TIER_SOURCE,
    TIERS,
    best_tier,
    next_tier,
    overall,
    package,
    readiness_label,
)
from ui import GEN, ICONS, PALETTE, ROUND_NAMES, SHORT, cvars, ring, round_levels, round_scores, salary_table, state

ss = state()
p = ss.profile
scores = round_scores()
levels = round_levels(scores)

st.markdown('<div class="eyebrow">Your report</div>', unsafe_allow_html=True)
st.markdown("## Placement readiness report")

taken = [k for k, v in scores.items() if v is not None]
if len(taken) < 2:
    st.info("Score at least two rounds (Practice or the Mock test) to build your report. "
            "The full mock test gives the most reliable result.")
    c1, c2, _ = st.columns([1.2, 1.1, 2])
    if c1.button("🚀  Take the mock test", type="primary"):
        st.switch_page("views/mock.py")
    if c2.button("🎯  Practise"):
        st.switch_page("views/practice.py")
    st.stop()

ov = overall(scores)
label = readiness_label(ov)
tier, blockers = best_tier(scores)
nt = next_tier(tier)
pk = package(scores, salary_table(), p["track"], p["city"])
if len(taken) < 5:
    st.warning(f"Rounds not taken yet: {', '.join(ROUND_NAMES[k] for k in ROUND_NAMES if k not in taken)}. "
               "Your level and package use only the rounds you took.")

c1, c2, c3 = st.columns([1, 1.25, 1.25])
with c1:
    st.markdown(f'<div class="card glow" style="text-align:center">{ring(ov, 150, "readiness")}'
                f'<div style="font-family:Plus Jakarta Sans;font-weight:700;margin-top:.3rem">{label}</div></div>',
                unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="card"><div class="eyebrow">Package you can target</div>'
                f'<div class="money">₹{pk.low:.1f} – {pk.high:.1f} LPA</div>'
                f'<p style="color:var(--muted);font-size:.86rem;margin:.4rem 0 0">{html.escape(pk.note)}</p></div>',
                unsafe_allow_html=True)
with c3:
    tname = tier.name if tier else "Not yet at campus-drive level"
    ex = tier.examples if tier else "Startups and small IT firms; aim for mass-recruiter drives next."
    st.markdown(f'<div class="card"><div class="eyebrow" style="color:var(--royal)">Companies you are ready for</div>'
                f'<div style="font-family:Plus Jakarta Sans;font-weight:700;font-size:1.15rem;margin:.2rem 0">{tname}</div>'
                f'<p style="color:var(--muted);font-size:.84rem;margin:0">{html.escape(ex)}</p></div>',
                unsafe_allow_html=True)

st.markdown('<div class="tierline">' + "".join(
    f'<div class="{"hit" if tier and TIERS.index(t) <= TIERS.index(tier) else ""}"><b>{t.name}</b>'
    f'₹{t.lpa[0]:g}–{t.lpa[1]:g} LPA · overall {t.overall}+</div>' for t in TIERS) + "</div>",
    unsafe_allow_html=True)

st.write("")
cols = st.columns(5)
for col, k in zip(cols, ROUND_NAMES, strict=True):
    col.markdown(f'<div class="card mini" style="{cvars(k)}">{ICONS[k]}<br>{ring(scores.get(k), 84, colors=PALETTE[k])}'
                 f'<div class="t">{SHORT[k]}</div>'
                 f'<div style="color:var(--muted);font-size:.78rem">{levels.get(k, "not taken")}</div></div>',
                 unsafe_allow_html=True)

st.write("")
a, b = st.columns(2)
with a:
    st.markdown("#### What to improve next")
    if blockers and nt:
        st.markdown(f"To reach **{nt.name}** (₹{nt.lpa[0]:g}–{nt.lpa[1]:g} LPA):")
        for x in blockers:
            st.markdown(f"- Raise **{x.split(' ')[0]}** from {x.split(' ', 1)[1].replace('→', 'to')}")
    else:
        st.markdown("You clear every tier we measure. Keep practising coding contests and mock interviews.")
with b:
    st.markdown("#### Fresher market for your role")
    m = pk.market
    st.markdown(f"Job posts for **{p['track']}** in **{p['city']}**: middle half earn "
                f"**₹{m['p25']:.1f}–{m['p75']:.1f} LPA** (median ₹{m['p50']:.1f} L, top 10% above ₹{m['p90']:.1f} L).")
    st.caption("For freshers, the company tier you clear moves pay far more than role or city.")


def weakest_topics() -> list[tuple[str, str, float]]:
    out = []
    for rk in GEN:
        for t, (ok, n) in ss.trackers[rk].by_topic().items():
            out.append((rk, t, ok / n))
    return sorted(out, key=lambda x: x[2])


def plan() -> list[tuple[str, str]]:
    weak = [t for _, t, a in weakest_topics() if a < 0.7][:4]
    order = sorted((k for k in scores if scores[k] is not None), key=lambda k: scores[k])
    tasks = []
    for t in weak:
        tasks.append(f"Revise {t}: learn the method, then solve 20 practice questions on it.")
    for k in order[:2]:
        tasks.append({"aptitude": "Timed aptitude set: 20 questions in 25 minutes (TCS NQT pace).",
                      "reasoning": "Reasoning drill: 15 series + 10 puzzles; note the trick for each miss.",
                      "technical": "Code daily: 3 easy + 1 medium problem on arrays/strings; revise DBMS joins.",
                      "communication": "Write one 120-word email or opinion daily; read it aloud and fix errors.",
                      "hr": "Record 'Tell me about yourself' and one STAR story; trim to 90 seconds.",
                      }[k])
    tasks.append("Take the full mock test again and compare your report.")
    days = [f"Day {i}" for i in range(1, 8)]
    while len(tasks) < 7:
        tasks.insert(-1, "Mixed practice: 10 aptitude + 10 reasoning + 5 technical questions.")
    return list(zip(days, tasks[:7], strict=True))


def details() -> dict:
    out = {}
    for k in ROUND_NAMES:
        if k in GEN:
            tr = ss.trackers[k]
            out[k] = {"accuracy": tr.accuracy if tr.answers else None, "answered": len(tr.answers),
                      "avg_seconds": tr.avg_seconds, "topics": tr.by_topic()}
        elif k == "hr":
            out[k] = {"answered": len(ss.hr)}
    if ss.writing:
        out["communication"]["answered"] = out["communication"].get("answered", 0) + len(ss.writing)
    return out


comm_traits, comm_tips = {}, []
if ss.writing:
    for t in TRAITS:
        comm_traits[t] = sum(f.scores[t] for _, f in ss.writing) / len(ss.writing)
    comm_tips = ss.writing[-1][1].tips
hr_items = [(hrmod.BY_KEY[k].text, r.score, r.tips[1:] or r.tips) for k, r in ss.hr]

data = ReportData(
    name=p["name"] or "Candidate", track=p["track"], city=p["city"], scores=scores, levels=levels,
    details=details(), overall=ov, readiness=label,
    tier_name=tier.name if tier else "Not yet at campus-drive level",
    tier_examples=tier.examples if tier else "Startups and small IT firms. Next goal: mass-recruiter drives.",
    blockers=blockers, next_tier_name=nt.name if nt else "", package_low=pk.low, package_high=pk.high,
    package_note=pk.note, market=pk.market, comm_traits=comm_traits, comm_tips=comm_tips, hr_items=hr_items,
    plan=plan(), sources=TIER_SOURCE + " Market data: " + salary_table().t["source"] + ".",
)

st.write("")
st.markdown("#### Your 7-day plan")
for d, t in data.plan:
    st.markdown(f"**{d}** · {t}")

st.write("")
with st.spinner("Preparing your PDF…"):
    pdf = build_pdf(data)
fname = f"InterviewReady_report_{(p['name'] or 'candidate').replace(' ', '_')}.pdf"
st.download_button("📄  Download my PDF report", pdf, file_name=fname, mime="application/pdf", type="primary")
st.caption("3 pages with charts: your level, company tier, ₹ package, topic strengths and a 7-day plan.")
