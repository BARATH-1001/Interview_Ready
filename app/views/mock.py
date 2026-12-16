import streamlit as st

from interviewready.adaptive import Tracker
from ui import GEN, ICONS, state
from views.widgets import hr_answer, mcq, next_question, writing_task

STEPS = [  # (round, kind, how many)
    ("aptitude", "mcq", 8), ("reasoning", "mcq", 8), ("technical", "mcq", 8),
    ("communication", "mcq", 5), ("communication", "write", 1), ("hr", "hr", 2),
]
LABEL = {"aptitude": "Aptitude", "reasoning": "Reasoning", "technical": "Technical",
         "communication": "Communication", "hr": "HR"}
HR_QS = ["intro", "challenge"]
WRITE_Q = "email"

ss = state()
mk = ss.setdefault("mock", None)

st.markdown('<div class="eyebrow">Full mock test · about 30 minutes</div>', unsafe_allow_html=True)
st.markdown("## Placement mock test")

if mk is None:
    st.markdown("Five rounds, the way campus drives run them: **8 aptitude**, **8 reasoning**, **8 technical**, "
                "**5 verbal + 1 writing task**, and **2 HR questions**. Questions adapt to your answers.")
    st.info("Starting a mock test clears your earlier practice scores, so the report reflects this test only.")
    if st.button("Start the mock test", type="primary"):
        ss.trackers = {k: Tracker() for k in GEN}
        ss.writing, ss.hr, ss.q = [], [], {}
        for k in list(ss.keys()):
            if str(k).startswith(("m_wres", "m_hrres")):
                del ss[k]
        ss.mock = {"step": 0, "count": 0}
        st.rerun()
    st.stop()

step, count = mk["step"], mk["count"]
html_steps = []
for i, (rk, kind, n) in enumerate(STEPS):
    cls = "done" if i < step else "on" if i == step else ""
    name = LABEL[rk] + (" · writing" if kind == "write" else "")
    html_steps.append(f'<div class="{cls}">{ICONS[rk]} {name}<br><small>{"✓ done" if i < step else f"{n} q"}</small></div>')
st.markdown('<div class="steps">' + "".join(html_steps) + "</div>", unsafe_allow_html=True)

if step >= len(STEPS):
    st.balloons()
    st.success("🎉 Mock test complete! Your report is ready.")
    c1, c2 = st.columns([1, 3])
    if c1.button("📄  See my report", type="primary"):
        st.switch_page("views/report.py")
    if c2.button("Take another mock test"):
        ss.mock = None
        st.rerun()
    st.stop()

rk, kind, n = STEPS[step]
st.progress(count / n, text=f"{LABEL[rk]}: question {min(count + 1, n)} of {n}")


def advance():
    mk["count"] += 1
    if mk["count"] >= n:
        mk["step"] += 1
        mk["count"] = 0


if kind == "mcq":
    if mcq(rk, None, key="m") and st.button("Next →", type="primary", key=f"m_next_{step}_{count}"):
        next_question(rk)
        advance()
        st.rerun()
elif kind == "write":
    if writing_task("m", WRITE_Q) and st.button("Next round →", type="primary", key="m_next_w"):
        advance()
        st.rerun()
else:
    qk = HR_QS[count]
    if hr_answer("m", qk) and st.button("Next →" if count + 1 < n else "Finish test →", type="primary",
                                        key=f"m_next_hr_{count}"):
        advance()
        st.rerun()
