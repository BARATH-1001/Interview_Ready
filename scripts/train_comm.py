"""Train and evaluate the communication scorer on ELLIPSE.

    python scripts/train_comm.py            # embed, cross-validate, train final model

Evaluation uses 5-fold GroupKFold by essay prompt, so every score is measured
on topics the model never saw. Each essay is scored twice: in full, and cut
to a short "interview answer" (first sentences up to 60-150 words), because
answers typed in the app are short.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from interviewready.communication import (  # noqa: E402
    TRAITS,
    CommModel,
    feature_matrix,
    truncate_words,
)

RAW = ROOT / "data" / "raw" / "ellipse_train.csv"
PROC = ROOT / "data" / "processed"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"
EMB_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
ALPHA = {"emb": 10.0, "feat": 1.0, "both": 10.0}


def embed(texts: list[str]) -> np.ndarray:
    from sentence_transformers import SentenceTransformer

    m = SentenceTransformer(EMB_MODEL, device="cpu")
    m.max_seq_length = 256
    return m.encode(texts, batch_size=32, show_progress_bar=False, normalize_embeddings=True)


def load() -> pd.DataFrame:
    df = pd.read_csv(RAW)
    df = df.dropna(subset=["full_text", *TRAITS]).reset_index(drop=True)
    rng = np.random.default_rng(7)
    df["short_text"] = [truncate_words(t, int(rng.integers(60, 151))) for t in df["full_text"]]
    return df


def cached(name: str, fn):
    PROC.mkdir(parents=True, exist_ok=True)
    p = PROC / name
    if p.exists():
        return np.load(p)
    t = time.time()
    arr = fn()
    np.save(p, arr)
    print(f"  {name}: {arr.shape} in {time.time() - t:.0f}s", flush=True)
    return arr


def design(kind: str, emb: np.ndarray, feat_scaled: np.ndarray) -> np.ndarray:
    return {"emb": emb, "feat": feat_scaled, "both": np.hstack([emb, feat_scaled])}[kind]


def qwk(a: np.ndarray, b: np.ndarray) -> float:
    """Quadratic weighted kappa on the 0.5-step rating scale (1, 1.5, ..., 5)."""
    ra = np.clip(np.round(a * 2), 2, 10).astype(int) - 2
    rb = np.clip(np.round(b * 2), 2, 10).astype(int) - 2
    k = 9
    o = np.zeros((k, k))
    for i, j in zip(ra, rb, strict=True):
        o[i, j] += 1
    w = np.array([[(i - j) ** 2 for j in range(k)] for i in range(k)]) / (k - 1) ** 2
    e = np.outer(o.sum(1), o.sum(0)) / o.sum()
    return float(1 - (w * o).sum() / (w * e).sum())


def scores(y: np.ndarray, p: np.ndarray) -> dict:
    rmse = np.sqrt(((y - p) ** 2).mean(0))
    out = {"mcrmse": float(rmse.mean())}
    for i, t in enumerate(TRAITS):
        out[t] = {"rmse": float(rmse[i]),
                  "r": float(np.corrcoef(y[:, i], p[:, i])[0, 1]) if p[:, i].std() > 0 else 0.0,
                  "within_0_5": float((np.abs(y[:, i] - p[:, i]) <= 0.5).mean()),
                  "qwk": qwk(y[:, i], p[:, i])}
    return out


def main() -> None:
    t0 = time.time()
    df = load()
    print(f"ELLIPSE: {len(df)} essays, {df['prompt'].nunique()} prompts", flush=True)
    y = df[TRAITS].to_numpy(float)
    e_full = cached("emb_full.npy", lambda: embed(df["full_text"].tolist()))
    e_short = cached("emb_short.npy", lambda: embed(df["short_text"].tolist()))
    f_full = cached("feat_full.npy", lambda: feature_matrix(df["full_text"].tolist()))
    f_short = cached("feat_short.npy", lambda: feature_matrix(df["short_text"].tolist()))

    groups = df["prompt"].to_numpy()
    n_folds = min(5, len(set(groups)))
    pred = {(k, v): np.zeros_like(y) for k in ("mean", "emb", "feat", "both") for v in ("full", "short")}
    for tr, te in GroupKFold(n_splits=n_folds).split(e_full, y, groups):
        sc = StandardScaler().fit(np.vstack([f_full[tr], f_short[tr]]))
        fs = {"full": sc.transform(f_full), "short": sc.transform(f_short)}
        es = {"full": e_full, "short": e_short}
        ytr = np.vstack([y[tr], y[tr]])
        for view in ("full", "short"):
            pred[("mean", view)][te] = y[tr].mean(0)
        for kind in ("emb", "feat", "both"):
            xtr = np.vstack([design(kind, es["full"][tr], fs["full"][tr]),
                             design(kind, es["short"][tr], fs["short"][tr])])
            m = Ridge(alpha=ALPHA[kind]).fit(xtr, ytr)
            for view in ("full", "short"):
                pred[(kind, view)][te] = np.clip(m.predict(design(kind, es[view][te], fs[view][te])), 1, 5)

    metrics = {"data": {"essays": int(len(df)), "prompts": int(df["prompt"].nunique()),
                        "split": f"{n_folds}-fold GroupKFold by prompt (unseen topics)"}}
    for (kind, view), p in pred.items():
        metrics.setdefault(view, {})[kind] = scores(y, p)
    for view in ("full", "short"):
        row = {k: round(metrics[view][k]["mcrmse"], 3) for k in ("mean", "feat", "emb", "both")}
        print(f"  MCRMSE {view:5s}: {row}", flush=True)
        b = metrics[view]["both"]["Overall"]
        print(f"    overall: rmse {b['rmse']:.3f} r {b['r']:.3f} within0.5 {b['within_0_5']:.3f} "
              f"qwk {b['qwk']:.3f}", flush=True)

    # final model on everything (full + short views)
    sc = StandardScaler().fit(np.vstack([f_full, f_short]))
    x = np.vstack([np.hstack([e_full, sc.transform(f_full)]), np.hstack([e_short, sc.transform(f_short)])])
    yy = np.vstack([y, y])
    model = CommModel(scaler=sc, models={t: Ridge(alpha=ALPHA["both"]).fit(x, yy[:, i])
                                         for i, t in enumerate(TRAITS)},
                      meta={"embedding": EMB_MODEL, "essays": int(len(df))})
    MODELS.mkdir(exist_ok=True)
    joblib.dump(model, MODELS / "comm_model.joblib", compress=3)

    REPORTS.mkdir(exist_ok=True)
    mpath = REPORTS / "metrics.json"
    allm = json.loads(mpath.read_text()) if mpath.exists() else {}
    allm["communication"] = metrics
    mpath.write_text(json.dumps(allm, indent=1))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
