"""Question, writing and HR answer widgets used by both Practice and the Mock test."""

from __future__ import annotations

import html
import time

import streamlit as st

from interviewready import hr as hrmod
from interviewready.verbal import WRITING_PROMPTS
from ui import GEN, ICONS, ROUND_NAMES, cvars, embed, ring, score_writing, state

LEVEL = {1: "Easy", 2: "Medium", 3: "Hard"}


def _new_question(rk: str, topic: str | None):
    ss = state()
    seen = ss.setdefault("seen", set())
    tr = ss.trackers[rk]
    level = tr.next_level()
    q = None
    for _ in range(12):
        q = GEN[rk].make(ss.rng, level, topic)
        if q.qid not in seen:
            break
    seen.add(q.qid)
    ss.q[rk] = {"q": q, "t0": time.time(), "done": False, "pick": None}


def mcq(rk: str, topic: str | None = None, key: str = "p") -> bool:
    """Show one adaptive question. Returns True once the current question is answered."""
    ss = state()
    cur = ss.q.get(rk)
    if cur is None or (topic and cur["q"].topic != topic and not cur["done"]):
        _new_question(rk, topic)
        cur = ss.q[rk]
    q = cur["q"]
    with st.container(key=f"{key}_{rk}_qcard"):
        st.markdown(
            f'<div class="qcard"><div class="qmeta"><span class="pill round-pill" style="{cvars(rk)}">{ICONS[rk]} {ROUND_NAMES[rk]}</span>'
            f'<span class="pill">{html.escape(q.topic)}</span>'
            f'<span class="pill {"ok" if q.level == 1 else "warn" if q.level == 2 else "bad"}">{LEVEL[q.level]}</span>'
            f'</div><div class="qtext">{html.escape(q.text)}</div></div>', unsafe_allow_html=True)
        if q.code:
            st.code(q.code, language="sql" if q.topic == "SQL" else "python")
        pick = st.radio("Choose one answer", q.options, index=None, key=f"{key}_{q.qid}",
                        disabled=cur["done"], label_visibility="collapsed")
        if not cur["done"]:
            if st.button("Submit answer", type="primary", key=f"{key}_{q.qid}_go", disabled=pick is None):
                ok = q.options.index(pick) == q.answer
                ss.trackers[rk].add(q.level, q.topic, ok, time.time() - cur["t0"])
                cur.update(done=True, pick=pick, ok=ok)
                st.rerun()
            return False
        ok = cur.get("ok")
        msg = ("✅ <b>Correct!</b>" if ok else f"❌ Not quite. Correct answer: <b>{html.escape(str(q.correct))}</b>")
        st.markdown(f'<div class="verdict {"ok" if ok else "bad"}">{msg}<div style="margin-top:.35rem;color:var(--muted)">'
                    f'💡 {html.escape(q.explanation)}</div></div>', unsafe_allow_html=True)
    return True


def next_question(rk: str) -> None:
    state().q.pop(rk, None)


def writing_task(key: str = "p", prompt_key: str | None = None) -> bool:
    """A written prompt scored by the trained communication model. True once scored."""
    ss = state()
    keys = [p[0] for p in WRITING_PROMPTS]
    if prompt_key is None:
        prompt_key = st.selectbox("Writing task", keys, key=f"{key}_wprompt",
                                  format_func=lambda k: {p[0]: p[1] for p in WRITING_PROMPTS}[k][:70] + "…")
    text_prompt = {p[0]: p[1] for p in WRITING_PROMPTS}[prompt_key]
    st.markdown(f'<div class="qcard"><div class="qmeta"><span class="pill round-pill" style="{cvars("communication")}">🗣️ Communication</span>'
                f'<span class="pill">Writing</span></div><div class="qtext">{html.escape(text_prompt)}</div></div>',
                unsafe_allow_html=True)
    with st.form(f"{key}_wform_{prompt_key}", border=False):
        text = st.text_area("Your answer", height=190, placeholder="Write 60–150 words…",
                            key=f"{key}_wtext_{prompt_key}")
        go = st.form_submit_button("Score my writing", type="primary")
    res_key = f"{key}_wres_{prompt_key}"
    if go:
        if len(text.split()) < 15:
            st.warning("Please write at least 15 words so the model can judge your English.")
        else:
            with st.spinner("Scoring your writing…"):
                fb = score_writing(text)
            ss.writing.append((prompt_key, fb))
            ss[res_key] = fb
    fb = ss.get(res_key)
    if fb is None:
        return False
    c1, c2 = st.columns([1, 2.4])
    with c1:
        st.markdown(ring(fb.score100, 140, "English score"), unsafe_allow_html=True)
    with c2:
        st.markdown("**Trait scores (1–5, like trained examiners)**")
        cols = st.columns(3)
        for i, (t, v) in enumerate((t, v) for t, v in fb.scores.items() if t != "Overall"):
            cols[i % 3].metric(t, f"{v:.1f}")
    for g in fb.good:
        st.markdown(f'<span class="pill ok">✓ {html.escape(g)}</span>', unsafe_allow_html=True)
    for tip in fb.tips:
        st.markdown(f"- {tip}")
    return True


def hr_answer(key: str = "p", qkey: str | None = None) -> bool:
    ss = state()
    if qkey is None:
        qkey = st.selectbox("HR question", [q.key for q in hrmod.QUESTIONS], key=f"{key}_hrq",
                            format_func=lambda k: hrmod.BY_KEY[k].text)
    q = hrmod.BY_KEY[qkey]
    st.markdown(f'<div class="qcard"><div class="qmeta"><span class="pill round-pill" style="{cvars("hr")}">🤝 HR interview</span>'
                f'<span class="pill">{"STAR story" if q.kind == "story" else "Pitch"}</span></div>'
                f'<div class="qtext">“{html.escape(q.text)}”</div></div>', unsafe_allow_html=True)
    st.caption("💡 " + q.tip)
    with st.form(f"{key}_hrform_{qkey}", border=False):
        text = st.text_area("Type your answer as you would say it", height=200,
                            placeholder="Speak naturally: 60–150 words is ideal…", key=f"{key}_hrtext_{qkey}")
        go = st.form_submit_button("Score my answer", type="primary")
    res_key = f"{key}_hrres_{qkey}"
    if go:
        if len(text.split()) < 8:
            st.warning("Write a little more (at least 8 words) so we can score it.")
        else:
            with st.spinner("Checking your answer…"):
                eng = score_writing(text).score100 if len(text.split()) >= 15 else 30
                res = hrmod.score_answer(q, text, embed, eng)
            ss.hr.append((qkey, res))
            ss[res_key] = res
    res = ss.get(res_key)
    if res is None:
        return False
    c1, c2 = st.columns([1, 2.4])
    with c1:
        st.markdown(ring(res.score, 140, "HR score"), unsafe_allow_html=True)
    with c2:
        for name, v in res.parts.items():
            st.progress(v / 100, text=f"{name}: {v}")
    if res.covered:
        st.markdown("".join(f'<span class="pill ok">✓ {html.escape(c)}</span>' for c in res.covered),
                    unsafe_allow_html=True)
    if res.flags:
        for f in res.flags:
            st.markdown(f'<span class="pill bad">⚠ {html.escape(f)}</span>', unsafe_allow_html=True)
    for t in res.tips:
        st.markdown(f"- {t}")
    return True
