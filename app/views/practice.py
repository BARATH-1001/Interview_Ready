import streamlit as st

from ui import GEN, ICONS, ROUND_NAMES, SHORT, ring, round_levels, round_scores, state
from views.widgets import hr_answer, mcq, next_question, writing_task

ss = state()
st.markdown('<div class="eyebrow">Practice</div>', unsafe_allow_html=True)
st.markdown("## Practise one round")

keys = list(ROUND_NAMES)
if not ss.get("practice_round"):
    ss["practice_round"] = ss.get("_last_round", "aptitude")


def _keep_round() -> None:
    # clicking the selected chip again would clear it; keep the last round instead
    if ss.get("practice_round"):
        ss["_last_round"] = ss["practice_round"]
    else:
        ss["practice_round"] = ss.get("_last_round", "aptitude")


rk = st.segmented_control("Round", keys, key="practice_round", on_change=_keep_round,
                          format_func=lambda k: f"{ICONS[k]} {SHORT[k]}",
                          label_visibility="collapsed") or ss["practice_round"]

left, right = st.columns([2.6, 1])
with right:
    sc = round_scores().get(rk)
    lv = round_levels(round_scores()).get(rk, "Answer 3+ to see your level")
    st.markdown(f'<div class="card" style="text-align:center">{ring(sc, 130, "your level")}'
                f'<div style="font-weight:700;margin-top:.2rem">{lv}</div></div>', unsafe_allow_html=True)
    if rk in GEN:
        tr = ss.trackers[rk]
        n = len(tr.answers)
        if n:
            st.caption(f"{n} answered · {tr.accuracy:.0%} correct · avg {tr.avg_seconds:.0f}s per question")
            for t, (ok, tot) in sorted(tr.by_topic().items(), key=lambda kv: kv[1][0] / kv[1][1]):
                cls = "ok" if ok / tot >= 0.7 else "warn" if ok / tot >= 0.4 else "bad"
                st.markdown(f'<span class="pill {cls}">{t}: {ok}/{tot}</span>', unsafe_allow_html=True)
    if rk == "hr" and ss.hr:
        st.caption(f"{len(ss.hr)} HR answers scored")

with left:
    if rk in ("aptitude", "reasoning", "technical"):
        topics = list(GEN[rk].GENERATORS)
        topic = st.pills("Topic", ["All topics", *topics], default="All topics", key=f"topic_{rk}",
                         label_visibility="collapsed")
        topic = None if topic in (None, "All topics") else topic
        if mcq(rk, topic, key="p") and st.button("Next question →", type="primary", key=f"next_{rk}"):
            next_question(rk)
            st.rerun()
    elif rk == "communication":
        mode = st.segmented_control("Part", ["Grammar & vocabulary", "Writing task"],
                                    default="Grammar & vocabulary", key="comm_mode", label_visibility="collapsed")
        if mode == "Writing task":
            writing_task("p")
        else:
            if mcq("communication", None, key="p") and st.button("Next question →", type="primary",
                                                                  key="next_comm"):
                next_question("communication")
                st.rerun()
    else:
        hr_answer("p")
