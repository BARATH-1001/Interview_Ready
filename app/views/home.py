import streamlit as st

from ui import BLURB, ICONS, ROUND_NAMES, SHORT, metrics, ring, round_scores, state

COLORS = {"aptitude": "#FF7A1A", "reasoning": "#3B4FE0", "technical": "#7C3AED",
          "communication": "#0EA5A4", "hr": "#12A150"}

state()
st.markdown(
    '<div class="hero"><div class="eyebrow">Placement prep · Indian IT jobs</div>'
    '<h1>Crack your placement,<br><span class="grad">one round at a time.</span></h1>'
    '<p class="lead">Practise all five rounds Indian companies use: aptitude, reasoning, technical, '
    'communication and HR. Questions adapt to your level, and at the end you get a PDF report with '
    'your level, the companies you are ready for and the package (₹ LPA) you can target.</p></div>',
    unsafe_allow_html=True)

c1, c2, _ = st.columns([1.3, 1.2, 2])
if c1.button("🚀  Take the full mock test", type="primary", width="stretch"):
    st.switch_page("views/mock.py")
if c2.button("🎯  Practise one round", width="stretch"):
    st.switch_page("views/practice.py")

st.write("")
scores = round_scores()
cols = st.columns(5)
for col, k in zip(cols, ROUND_NAMES, strict=True):
    with col:
        s = scores.get(k)
        st.markdown(
            f'<div class="card round"><div class="bar" style="background:{COLORS[k]}"></div>'
            f'<div style="display:flex;justify-content:space-between;align-items:center">'
            f'<span class="ico">{ICONS[k]}</span>{ring(s, 54)}</div>'
            f'<h4>{SHORT[k]}</h4><p>{BLURB[k]}</p></div>', unsafe_allow_html=True)
        if st.button("Practise", key=f"go_{k}", width="stretch"):
            st.session_state["practice_round"] = k
            st.switch_page("views/practice.py")

st.write("")
st.markdown("### How it works")
s1, s2, s3 = st.columns(3)
s1.markdown('<div class="card"><b>1 · Answer</b><p style="color:var(--muted)">Questions get harder or easier '
            'with your answers, like the real online tests (TCS NQT, AMCAT).</p></div>', unsafe_allow_html=True)
s2.markdown('<div class="card"><b>2 · Learn</b><p style="color:var(--muted)">Every answer comes with the method. '
            'Writing and HR answers get scores and tips from trained models.</p></div>', unsafe_allow_html=True)
s3.markdown('<div class="card"><b>3 · Get your report</b><p style="color:var(--muted)">A PDF with charts: your '
            'level, the company tier you clear and your ₹ package target.</p></div>', unsafe_allow_html=True)

m = metrics()
if m:
    st.write("")
    comm = m.get("communication", {}).get("short", {}).get("both", {}).get("Overall", {})
    sal = m.get("salary", {})
    a, b, c, d = st.columns(4)
    a.markdown('<div class="stat"><div class="n">∞</div><div class="l">aptitude, reasoning & code questions, '
               'answers computed by code</div></div>', unsafe_allow_html=True)
    if comm:
        b.markdown(f'<div class="stat"><div class="n">{comm["within_0_5"]:.0%}</div><div class="l">writing scores '
                   'within ½ point of trained examiners</div></div>', unsafe_allow_html=True)
    c.markdown(f'<div class="stat"><div class="n">{m.get("communication", {}).get("data", {}).get("essays", 0):,}'
               '</div><div class="l">graded essays the English model learned from</div></div>', unsafe_allow_html=True)
    if sal:
        d.markdown(f'<div class="stat"><div class="n">{sal["rows"]}</div><div class="l">real Indian fresher job '
                   'posts behind the ₹ estimates</div></div>', unsafe_allow_html=True)
