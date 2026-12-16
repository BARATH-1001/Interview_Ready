"""The placement-readiness report as a polished, easy-to-read A4 PDF.

Charts are drawn with matplotlib (gauge, radar, bars, salary range) and laid
out with fpdf2. DejaVu Sans (shipped with matplotlib) is embedded so ₹ and
other symbols print correctly.
"""

from __future__ import annotations

import datetime as dt
import io
import struct
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from fpdf import FPDF  # noqa: E402

from .bank import ROUNDS  # noqa: E402

# Tiranga Pro palette
NAVY = "#141B4D"
ROYAL = "#3B4FE0"
SAFFRON = "#FF7A1A"
GREEN = "#12A150"
ROSE = "#E5484D"
AMBER = "#F59E0B"
INK = "#1A1D33"
MUTED = "#646A86"
LINE = "#E8E3F0"
SOFT = "#F6F4FB"
SHORT = {"aptitude": "Aptitude", "reasoning": "Reasoning", "technical": "Technical",
         "communication": "Communication", "hr": "HR"}
ROUND_COLORS = {"aptitude": SAFFRON, "reasoning": ROYAL, "technical": "#7C3AED",
                "communication": "#0EA5A4", "hr": GREEN}


def rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def band_color(score: int) -> str:
    return GREEN if score >= 70 else ROYAL if score >= 55 else AMBER if score >= 40 else ROSE


@dataclass
class ReportData:
    name: str
    track: str
    city: str
    scores: dict  # round -> 0..100 or None
    levels: dict  # round -> label
    details: dict  # round -> {"accuracy":, "answered":, "avg_seconds":, "topics": {t: (ok, n)}}
    overall: int
    readiness: str
    tier_name: str
    tier_examples: str
    blockers: list
    next_tier_name: str
    package_low: float
    package_high: float
    package_note: str
    market: dict
    comm_traits: dict = field(default_factory=dict)  # trait -> 1..5
    comm_tips: list = field(default_factory=list)
    hr_items: list = field(default_factory=list)  # (question, score, tips)
    plan: list = field(default_factory=list)  # (day, task)
    sources: str = ""


# ------------------------------------------------------------------ charts

def _png(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight", transparent=True)
    plt.close(fig)
    return buf.getvalue()


def gauge(score: int, label: str) -> bytes:
    fig, ax = plt.subplots(figsize=(2.6, 2.6))
    c = band_color(score)
    ax.pie([score, 100 - score], colors=[c, "#ECE9F5"], startangle=90, counterclock=False,
           wedgeprops={"width": 0.22, "edgecolor": "white"})
    ax.text(0, 0.08, f"{score}", ha="center", va="center", fontsize=30, fontweight="bold", color=INK)
    ax.text(0, -0.28, "out of 100", ha="center", va="center", fontsize=8.5, color=MUTED)
    ax.set(aspect="equal")
    return _png(fig)


def radar(scores: dict) -> bytes:
    keys = [k for k in ROUNDS if scores.get(k) is not None]
    vals = [scores[k] for k in keys]
    if len(keys) < 3:
        return bars(scores)
    ang = np.linspace(0, 2 * np.pi, len(keys), endpoint=False).tolist()
    fig = plt.figure(figsize=(3.4, 3.4))
    ax = fig.add_subplot(111, polar=True)
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    for ring, col in ((55, AMBER), (68, ROYAL), (80, GREEN)):
        ax.plot(ang + ang[:1], [ring] * (len(keys) + 1), color=col, lw=0.8, ls="--", alpha=0.55)
    ax.fill(ang + ang[:1], vals + vals[:1], color=ROYAL, alpha=0.18)
    ax.plot(ang + ang[:1], vals + vals[:1], color=ROYAL, lw=2)
    for a, v, k in zip(ang, vals, keys, strict=True):
        ax.plot(a, v, "o", color=ROUND_COLORS[k], ms=6)
    ax.set_xticks(ang)
    ax.set_xticklabels([SHORT[k] for k in keys], fontsize=8.5, color=INK)
    ax.set_ylim(0, 100)
    ax.set_yticks([25, 50, 75])
    ax.set_yticklabels(["25", "50", "75"], fontsize=6, color=MUTED)
    ax.spines["polar"].set_color(LINE)
    ax.grid(color=LINE)
    return _png(fig)


def bars(scores: dict) -> bytes:
    keys = [k for k in ROUNDS if scores.get(k) is not None]
    vals = [scores[k] for k in keys]
    fig, ax = plt.subplots(figsize=(6.6, 2.4))
    y = np.arange(len(keys))[::-1]
    ax.barh(y, [100] * len(keys), color="#F1EEF8", height=0.56)
    ax.barh(y, vals, color=[ROUND_COLORS[k] for k in keys], height=0.56)
    for yy, v in zip(y, vals, strict=True):
        ax.text(v + 1.5, yy, f"{v}", va="center", fontsize=9, fontweight="bold", color=INK)
    for x, col, lab in ((55, AMBER, "Mass"), (68, ROYAL, "Digital"), (80, GREEN, "Specialist")):
        ax.axvline(x, color=col, lw=1, ls="--", alpha=0.7)
        ax.text(x, len(keys) - 0.35, lab, fontsize=6.5, color=col, ha="center")
    ax.set_yticks(y)
    ax.set_yticklabels([ROUNDS[k] for k in keys], fontsize=8.5, color=INK)
    ax.set_xlim(0, 108)
    ax.set_xticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    return _png(fig)


def topic_bars(topics: dict) -> bytes:
    items = sorted(topics.items(), key=lambda kv: (kv[1][0] / max(kv[1][1], 1), -kv[1][1]))
    if len(items) > 14:  # the 7 weakest and the 7 strongest
        items = items[:7] + items[-7:]
    names = [k for k, _ in items]
    acc = [100 * ok / max(n, 1) for _, (ok, n) in items]
    fig, ax = plt.subplots(figsize=(6.6, 0.24 * len(names) + 0.3))
    y = np.arange(len(names))
    ax.barh(y, [100] * len(names), color="#F1EEF8", height=0.6)
    ax.barh(y, acc, color=[band_color(int(a)) for a in acc], height=0.6)
    for yy, (_a, (_, (ok, n))) in zip(y, zip(acc, items, strict=True), strict=True):
        ax.text(101, yy, f"{ok}/{n}", va="center", fontsize=7.5, color=MUTED)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8, color=INK)
    ax.set_xlim(0, 112)
    ax.set_xticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    return _png(fig)


def traits_chart(traits: dict) -> bytes:
    names = [t for t in traits if t != "Overall"]
    vals = [traits[t] for t in names]
    fig, ax = plt.subplots(figsize=(6.6, 1.9))
    x = np.arange(len(names))
    ax.bar(x, [5] * len(names), color="#F1EEF8", width=0.55)
    ax.bar(x, vals, color=["#0EA5A4" if v >= 3.5 else AMBER if v >= 2.75 else ROSE for v in vals], width=0.55)
    for xx, v in zip(x, vals, strict=True):
        ax.text(xx, v + 0.12, f"{v:.1f}", ha="center", fontsize=8, fontweight="bold", color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=8, color=INK)
    ax.set_ylim(0, 5.6)
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    return _png(fig)


def salary_chart(market: dict, low: float, high: float) -> bytes:
    fig, ax = plt.subplots(figsize=(6.6, 1.25))
    top = max(market["p90"], high) * 1.12
    ax.barh(0, top, color="#F1EEF8", height=0.42)
    ax.barh(0, market["p75"] - market["p25"], left=market["p25"], color="#D9DCF7", height=0.42)
    ax.barh(0, high - low, left=low, color=SAFFRON, height=0.42)
    ax.plot([market["p50"]] * 2, [-0.3, 0.3], color=NAVY, lw=1.5)
    ax.text(market["p50"], 0.38, f"Market median ₹{market['p50']:.1f} L", ha="center", fontsize=7, color=NAVY)
    ax.text((low + high) / 2, -0.42, f"Your target ₹{low:.1f}–{high:.1f} L", ha="center", va="top",
            fontsize=8, fontweight="bold", color=SAFFRON)
    ax.set_xlim(0, top)
    ax.set_ylim(-0.75, 0.65)
    ax.set_yticks([])
    ax.set_xticks(np.arange(0, top, 2 if top < 16 else 4))
    ax.set_xticklabels([f"₹{v:g}L" for v in np.arange(0, top, 2 if top < 16 else 4)], fontsize=7, color=MUTED)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(LINE)
    return _png(fig)


# ------------------------------------------------------------------ PDF

FONT_DIR = Path(matplotlib.get_data_path()) / "fonts" / "ttf"


class _PDF(FPDF):
    def __init__(self, who: str):
        super().__init__(format="A4")
        self.who = who
        self.add_font("dv", "", str(FONT_DIR / "DejaVuSans.ttf"))
        self.add_font("dv", "B", str(FONT_DIR / "DejaVuSans-Bold.ttf"))
        self.set_auto_page_break(True, margin=16)
        self.set_margins(14, 14, 14)

    def footer(self):
        self.set_y(-11)
        self.set_font("dv", "", 7)
        self.set_text_color(*rgb(MUTED))
        self.cell(0, 5, f"InterviewReady · Placement readiness report for {self.who} · page {self.page_no()}/{{nb}}",
                  align="C")


def _h(pdf: _PDF, text: str, color: str = NAVY, size: float = 12.5) -> None:
    pdf.set_font("dv", "B", size)
    pdf.set_text_color(*rgb(color))
    pdf.cell(0, 8, text, new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(*rgb(SAFFRON))
    pdf.set_line_width(0.7)
    y = pdf.get_y()
    pdf.line(pdf.l_margin, y, pdf.l_margin + 16, y)
    pdf.ln(2.5)


def _p(pdf: _PDF, text: str, size: float = 9, color: str = INK, bold: bool = False, h: float = 4.8) -> None:
    pdf.set_font("dv", "B" if bold else "", size)
    pdf.set_text_color(*rgb(color))
    pdf.multi_cell(0, h, text, new_x="LMARGIN", new_y="NEXT")


def _card(pdf: _PDF, x: float, y: float, w: float, h: float, fill: str = SOFT, border: str = LINE) -> None:
    pdf.set_fill_color(*rgb(fill))
    pdf.set_draw_color(*rgb(border))
    pdf.set_line_width(0.3)
    pdf.rect(x, y, w, h, style="DF", round_corners=True, corner_radius=3)


def _img(pdf: _PDF, png: bytes, x: float, y: float, w: float) -> float:
    """Place a PNG at width w (mm); returns its height in mm."""
    pw, ph = struct.unpack(">II", png[16:24])
    h = w * ph / pw
    pdf.image(io.BytesIO(png), x=x, y=y, w=w)
    return h


def _flow_img(pdf: _PDF, png: bytes, w: float, gap: float = 3) -> None:
    """Place a PNG at the cursor, starting a new page if it does not fit."""
    pw, ph = struct.unpack(">II", png[16:24])
    h = w * ph / pw
    if pdf.get_y() + h > pdf.h - 18:
        pdf.add_page()
    y = pdf.get_y()
    _img(pdf, png, pdf.l_margin, y, w)
    pdf.set_y(y + h + gap)


def build_pdf(d: ReportData) -> bytes:
    pdf = _PDF(d.name or "candidate")
    pdf.alias_nb_pages()
    W = pdf.w - pdf.l_margin - pdf.r_margin
    L = pdf.l_margin

    # ---------------- page 1: the big picture
    pdf.add_page()
    pdf.set_fill_color(*rgb(NAVY))
    pdf.rect(0, 0, pdf.w, 40, style="F")
    for i, col in enumerate((SAFFRON, "#FFFFFF", GREEN)):
        pdf.set_fill_color(*rgb(col))
        pdf.rect(0, 40 + i * 1.1, pdf.w, 1.1, style="F")
    pdf.set_xy(L, 9)
    pdf.set_font("dv", "B", 19)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 9, "Placement Readiness Report", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("dv", "", 9.5)
    pdf.set_text_color(*rgb("#C9CDF5"))
    pdf.cell(0, 6, f"{d.name or 'Candidate'}  ·  {d.track}  ·  {d.city}  ·  {dt.date.today():%d %b %Y}",
             new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("dv", "", 8)
    pdf.cell(0, 5, "InterviewReady · aptitude · reasoning · technical · communication · HR",
             new_x="LMARGIN", new_y="NEXT")

    y0 = 50
    _card(pdf, L, y0, 62, 72, fill="#FFFFFF")
    _img(pdf, gauge(d.overall, d.readiness), L + 9, y0 + 3, 44)
    pdf.set_xy(L, y0 + 50)
    pdf.set_font("dv", "B", 10.5)
    pdf.set_text_color(*rgb(band_color(d.overall)))
    pdf.multi_cell(62, 5.2, d.readiness, align="C")
    pdf.set_x(L)
    pdf.set_font("dv", "", 7.5)
    pdf.set_text_color(*rgb(MUTED))
    pdf.multi_cell(62, 4, "Overall placement readiness", align="C")

    x1 = L + 66
    w1 = W - 66
    _card(pdf, x1, y0, w1, 33, fill="#FFF4EA", border="#FFD9BA")
    pdf.set_xy(x1 + 5, y0 + 4)
    pdf.set_font("dv", "", 8)
    pdf.set_text_color(*rgb(MUTED))
    pdf.cell(w1 - 10, 4.5, "PACKAGE YOU CAN TARGET TODAY", new_x="LEFT", new_y="NEXT")
    pdf.set_font("dv", "B", 22)
    pdf.set_text_color(*rgb(SAFFRON))
    pdf.cell(w1 - 10, 11, f"₹{d.package_low:.1f} – {d.package_high:.1f} LPA", new_x="LEFT", new_y="NEXT")
    pdf.set_font("dv", "", 8)
    pdf.set_text_color(*rgb(INK))
    pdf.multi_cell(w1 - 10, 4.2, d.package_note)

    _card(pdf, x1, y0 + 37, w1, 35, fill="#EEF0FF", border="#D5DAFB")
    pdf.set_xy(x1 + 5, y0 + 41)
    pdf.set_font("dv", "", 8)
    pdf.set_text_color(*rgb(MUTED))
    pdf.cell(w1 - 10, 4.5, "COMPANIES YOU ARE READY FOR", new_x="LEFT", new_y="NEXT")
    pdf.set_font("dv", "B", 11)
    pdf.set_text_color(*rgb(ROYAL))
    pdf.cell(w1 - 10, 6.5, d.tier_name, new_x="LEFT", new_y="NEXT")
    pdf.set_font("dv", "", 8)
    pdf.set_text_color(*rgb(INK))
    pdf.multi_cell(w1 - 10, 4.2, d.tier_examples)

    pdf.set_y(y0 + 78)
    _h(pdf, "Your five rounds at a glance")
    yb = pdf.get_y()
    _img(pdf, radar(d.scores), L - 2, yb, 78)
    xs = L + 80
    pdf.set_xy(xs, yb + 2)
    for k in ROUNDS:
        s = d.scores.get(k)
        pdf.set_x(xs)
        pdf.set_fill_color(*rgb(ROUND_COLORS[k]))
        pdf.rect(xs, pdf.get_y() + 1.6, 2.6, 2.6, style="F", round_corners=True, corner_radius=0.8)
        pdf.set_x(xs + 5)
        pdf.set_font("dv", "B", 9.5)
        pdf.set_text_color(*rgb(INK))
        pdf.cell(55, 6, ROUNDS[k])
        if s is None:
            pdf.set_font("dv", "", 8.5)
            pdf.set_text_color(*rgb(MUTED))
            pdf.cell(0, 6, "not taken", new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.set_text_color(*rgb(band_color(s)))
            pdf.cell(14, 6, f"{s}")
            pdf.set_font("dv", "", 8.5)
            pdf.set_text_color(*rgb(MUTED))
            pdf.cell(0, 6, d.levels.get(k, ""), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2.2)
    pdf.set_x(xs)
    pdf.set_font("dv", "", 7.5)
    pdf.set_text_color(*rgb(MUTED))
    pdf.multi_cell(W - 80, 3.8, "Dashed rings: the bars for mass-recruiter (55), digital (68) and specialist (80) roles.")

    pdf.set_y(max(pdf.get_y(), yb + 80) + 2)
    taken = {k: v for k, v in d.scores.items() if v is not None}
    if taken:
        best = max(taken, key=taken.get)
        worst = min(taken, key=taken.get)
        allt = {}
        for det in d.details.values():
            allt.update(det.get("topics") or {})
        weak_t = sorted(allt, key=lambda t: allt[t][0] / max(allt[t][1], 1))[:2]
        cards = [("STRONGEST ROUND", SHORT[best], f"{taken[best]}/100", GREEN, "#EAF8F0"),
                 ("NEEDS MOST WORK", SHORT[worst], f"{taken[worst]}/100", ROSE, "#FDEEEF"),
                 ("PRACTISE FIRST", ", ".join(weak_t) or "—", "weakest topics", AMBER, "#FFF6E5")]
        cw = (W - 8) / 3
        yc = pdf.get_y()
        for i, (cap, big, small, col, bg) in enumerate(cards):
            x = L + i * (cw + 4)
            _card(pdf, x, yc, cw, 24, fill=bg, border=bg)
            pdf.set_xy(x + 4, yc + 3)
            pdf.set_font("dv", "", 7)
            pdf.set_text_color(*rgb(MUTED))
            pdf.cell(cw - 8, 4, cap, new_x="LEFT", new_y="NEXT")
            pdf.set_font("dv", "B", 11 if len(big) < 22 else 9)
            pdf.set_text_color(*rgb(col))
            pdf.cell(cw - 8, 7, big, new_x="LEFT", new_y="NEXT")
            pdf.set_font("dv", "", 7.5)
            pdf.set_text_color(*rgb(INK))
            pdf.cell(cw - 8, 4, small)
        pdf.set_y(yc + 30)
    _h(pdf, "What stands between you and the next level")
    if d.blockers:
        _p(pdf, f"To reach {d.next_tier_name}, raise:", bold=True)
        for b in d.blockers[:5]:
            _p(pdf, "•  " + b.replace("→", "→ target"), size=9)
    else:
        _p(pdf, "You clear every tier we measure. Keep practising mock interviews and coding contests.")

    # ---------------- page 2: round by round
    pdf.add_page()
    _h(pdf, "Score in each round")
    _flow_img(pdf, bars(d.scores), W, gap=4)
    pdf.set_font("dv", "B", 8.5)
    pdf.set_fill_color(*rgb(NAVY))
    pdf.set_text_color(255, 255, 255)
    cols = [("Round", 52), ("Score", 22), ("Level", 34), ("Correct", 28), ("Avg time", 28), ("Questions", W - 164)]
    for t, w in cols:
        pdf.cell(w, 7, t, fill=True, align="C" if t != "Round" else "L")
    pdf.ln()
    pdf.set_font("dv", "", 8.5)
    for i, k in enumerate(ROUNDS):
        det = d.details.get(k, {})
        s = d.scores.get(k)
        pdf.set_fill_color(*rgb(SOFT if i % 2 == 0 else "#FFFFFF"))
        pdf.set_text_color(*rgb(INK))
        pdf.cell(52, 6.5, " " + ROUNDS[k], fill=True)
        pdf.set_text_color(*rgb(band_color(s) if s is not None else MUTED))
        pdf.cell(22, 6.5, "—" if s is None else str(s), fill=True, align="C")
        pdf.set_text_color(*rgb(INK))
        pdf.cell(34, 6.5, d.levels.get(k, "—"), fill=True, align="C")
        acc = det.get("accuracy")
        pdf.cell(28, 6.5, "—" if acc is None else f"{acc:.0%}", fill=True, align="C")
        sec = det.get("avg_seconds") or 0
        pdf.cell(28, 6.5, "—" if not sec else f"{sec:.0f} s", fill=True, align="C")
        pdf.cell(W - 164, 6.5, str(det.get("answered", 0) or "—"), fill=True, align="C")
        pdf.ln()
    pdf.ln(4)

    topics = {}
    for k in ("aptitude", "reasoning", "technical", "communication"):
        for t, v in (d.details.get(k, {}).get("topics") or {}).items():
            topics[t] = v
    if topics:
        _h(pdf, "Topics: strongest and weakest")
        _p(pdf, "Green = strong (70%+), blue = fair, amber/red = practise first.", size=8, color=MUTED)
        _flow_img(pdf, topic_bars(topics), W)

    # ---------------- page 3: communication, HR, salary, plan
    pdf.add_page()
    if d.comm_traits:
        _h(pdf, "Written English (scored by our trained model, 1–5)")
        _flow_img(pdf, traits_chart(d.comm_traits), W, gap=2)
        for tip in d.comm_tips[:4]:
            _p(pdf, "•  " + tip, size=8.8)
        pdf.ln(2)
    if d.hr_items:
        _h(pdf, "HR answers")
        for q, s, tips in d.hr_items[:4]:
            _p(pdf, f"{q}  —  {s}/100", bold=True, size=9, color=band_color(s))
            for t in tips[:2]:
                _p(pdf, "   •  " + t, size=8.3, color=INK, h=4.3)
            pdf.ln(1)
    if pdf.get_y() > pdf.h - 75:
        pdf.add_page()
    _h(pdf, "Your package vs the fresher market")
    _flow_img(pdf, salary_chart(d.market, d.package_low, d.package_high), W, gap=2)
    _p(pdf, (f"Fresher job posts for {d.track} in {d.city}: middle half earn ₹{d.market['p25']:.1f}–"
             f"{d.market['p75']:.1f} LPA (median ₹{d.market['p50']:.1f} L). For freshers, the company tier you "
             "clear moves pay far more than role or city."), size=8.3, color=MUTED, h=4.2)
    pdf.ln(2)
    if d.plan:
        if pdf.get_y() > pdf.h - 70:
            pdf.add_page()
        _h(pdf, "Your 7-day plan")
        for day, task in d.plan:
            pdf.set_font("dv", "B", 8.8)
            pdf.set_text_color(*rgb(SAFFRON))
            pdf.cell(16, 5.2, day)
            pdf.set_font("dv", "", 8.8)
            pdf.set_text_color(*rgb(INK))
            pdf.multi_cell(0, 5.2, task, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    _p(pdf, "How to read this report: scores are estimates from a short practice test, not a guarantee of "
            "selection. Packages are reported fresher CTCs; your offer letter is the final word. " + d.sources,
       size=7, color=MUTED, h=3.6)
    return bytes(pdf.output())
