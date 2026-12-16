"""Build the fresher salary table from real Indian job-post data.

Source: the processed salary rows of the ResumeMatch project (Naukri jobs
dataset by muhammetakkurt and India salary benchmarks 2026 by HarshitKZ,
both CC BY-NC 4.0). Only aggregate numbers are saved here (quantiles and
multipliers), never the postings themselves.

    python scripts/build_salary.py [path/to/india_salaries.parquet]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT.parent / "resumematch" / "data" / "processed" / "india_salaries.parquet"
OUT = ROOT / "models" / "salary_table.json"
REPORTS = ROOT / "reports"

TRACKS = {  # app track -> ResumeMatch role families
    "Software Developer": ["Software Development"],
    "Web / Full Stack Developer": ["Web Development"],
    "Data Analyst / Data Scientist": ["Data & AI"],
    "Cloud / DevOps / Support": ["Cloud & Infrastructure", "Security"],
    "QA / Test Engineer": ["Testing"],
    "Mobile App Developer": ["Mobile"],
    "Business / Product / Design": ["Design & Product", "Product & Business", "Management",
                                    "Enterprise Platforms"],
}
CITY_GROUPS = {"Bengaluru": "Bengaluru", "Hyderabad": "Hyderabad", "Chennai": "Chennai", "Pune": "Pune",
               "Mumbai": "Mumbai", "Mumbai Suburbs": "Mumbai", "Navi Mumbai": "Mumbai", "Thane": "Mumbai",
               "Delhi NCR": "Delhi NCR", "Gurugram": "Delhi NCR", "Noida": "Delhi NCR", "Delhi": "Delhi NCR"}
QS = [round(q, 2) for q in np.arange(0.05, 0.96, 0.05)]
SHRINK = 25  # rows of evidence before a group's own numbers dominate


def prepare(path: Path) -> pd.DataFrame:
    s = pd.read_parquet(path)
    f = s[s["exp_years"] <= 1].copy()
    fam2track = {fam: t for t, fams in TRACKS.items() for fam in fams}
    f["track"] = f["family"].map(fam2track)
    f["cgroup"] = f["city"].map(CITY_GROUPS).fillna("Other cities")
    f = f.dropna(subset=["track", "salary_lpa"])
    f["log"] = np.log(f["salary_lpa"].astype(float))
    return f.reset_index(drop=True)


def fit(f: pd.DataFrame) -> dict:
    mu = f["log"].mean()
    track_off, city_off = {}, {}
    for t, g in f.groupby("track"):
        track_off[t] = float(len(g) / (len(g) + SHRINK) * (g["log"].mean() - mu))
    resid = f["log"] - mu - f["track"].map(track_off)
    for c, g in resid.groupby(f["cgroup"]):
        city_off[c] = float(len(g) / (len(g) + SHRINK) * g.mean())
    resid = f["log"] - mu - f["track"].map(track_off) - f["cgroup"].map(city_off)
    return {"mu": float(mu), "track": track_off, "city": city_off,
            "resid_q": {str(q): float(np.quantile(resid, q)) for q in QS}}


def predict_q(tab: dict, track: str, city: str, q: float) -> float:
    q = min(QS, key=lambda v: abs(v - q))
    lg = tab["mu"] + tab["track"].get(track, 0.0) + tab["city"].get(city, 0.0) + tab["resid_q"][str(q)]
    return float(np.exp(lg))


def evaluate(f: pd.DataFrame, k: int = 5) -> dict:
    rng = np.random.default_rng(0)
    fold = rng.integers(0, k, len(f))
    err_m, err_b, inside = [], [], []
    for i in range(k):
        tr, te = f[fold != i], f[fold == i]
        tab = fit(tr)
        base = float(np.exp(tr["log"].median()))
        for _, r in te.iterrows():
            med = predict_q(tab, r["track"], r["cgroup"], 0.5)
            lo, hi = predict_q(tab, r["track"], r["cgroup"], 0.25), predict_q(tab, r["track"], r["cgroup"], 0.75)
            y = float(r["salary_lpa"])
            err_m.append(abs(y - med))
            err_b.append(abs(y - base))
            inside.append(lo <= y <= hi)
    return {"rows": int(len(f)), "folds": k,
            "mae_lpa": round(float(np.mean(err_m)), 2),
            "median_abs_error_lpa": round(float(np.median(err_m)), 2),
            "baseline_mae_lpa": round(float(np.mean(err_b)), 2),
            "inside_p25_p75": round(float(np.mean(inside)), 3)}


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    f = prepare(path)
    tab = fit(f)
    tab["counts"] = {"track": f["track"].value_counts().to_dict(),
                     "city": f["cgroup"].value_counts().to_dict(), "rows": int(len(f))}
    tab["overall_q"] = {str(q): float(np.quantile(f["salary_lpa"].astype(float), q)) for q in QS}
    tab["source"] = ("Naukri jobs dataset (muhammetakkurt) and India salary benchmarks 2026 (HarshitKZ), "
                     "CC BY-NC 4.0; fresher postings (0-1 years) with a stated salary")
    ev = evaluate(f)
    tab["eval"] = ev
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(tab, indent=1))
    REPORTS.mkdir(exist_ok=True)
    mpath = REPORTS / "metrics.json"
    allm = json.loads(mpath.read_text()) if mpath.exists() else {}
    allm["salary"] = ev
    mpath.write_text(json.dumps(allm, indent=1))
    print(json.dumps(ev, indent=1))
    print({t: round(predict_q(tab, t, "Bengaluru", 0.5), 2) for t in TRACKS})


if __name__ == "__main__":
    main()
