"""Two more accuracy checks, saved to reports/metrics.json.

1. Adaptive test: simulate candidates with known ability under the Rasch
   model; compare the adaptive test with a fixed-difficulty one.
2. HR scorer: sample answers written at three quality levels; check the
   scorer orders them correctly. (Written by the developer: a sanity check.)
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from interviewready.adaptive import B, Tracker, p_correct  # noqa: E402

REPORTS = ROOT / "reports"


def simulate(n: int = 2000, q: int = 8, seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    thetas = rng.normal(0, 1.1, n)
    true = 100 * p_correct(thetas, 0.0)
    est_a, est_f = [], []
    for th in thetas:
        a, f = Tracker(), Tracker()
        for i in range(q):
            lv = a.next_level()
            a.add(lv, "x", rng.random() < p_correct(th, B[lv]))
            lvf = [1, 2, 3][i % 3]
            f.add(lvf, "x", rng.random() < p_correct(th, B[lvf]))
        est_a.append(a.score)
        est_f.append(f.score)
    est_a, est_f = np.array(est_a), np.array(est_f)
    return {"candidates": n, "questions": q,
            "adaptive_r": round(float(np.corrcoef(true, est_a)[0, 1]), 3),
            "fixed_r": round(float(np.corrcoef(true, est_f)[0, 1]), 3),
            "adaptive_mae": round(float(np.abs(true - est_a).mean()), 1),
            "fixed_mae": round(float(np.abs(true - est_f).mean()), 1)}


SAMPLES = {
    "intro": {
        "strong": "I am Priya, a final-year B.Tech Information Technology student at Anna University with a CGPA "
                  "of 8.4. I enjoy building data products. In my final-year project I built a Python and SQL "
                  "dashboard that predicts student dropouts with 82% accuracy, and during my two-month internship "
                  "at a Chennai startup I automated a weekly Excel report, saving the team about six hours a week. "
                  "I have also solved over 300 coding problems. I am applying for the data analyst role because it "
                  "combines my SQL and Python skills with my interest in solving business problems.",
        "average": "I am Rahul from Coimbatore. I completed my BE in computer science. I know Java, Python and "
                   "some SQL. I did a mini project on a library management system with my friends. I am a hard "
                   "working person and I am ready to learn new things. I want to join a good company and grow "
                   "my career in the IT field.",
        "weak": "my name is karthik my father is a farmer and my mother is a homemaker. i have one sister. "
                "my hobbies are playing cricket and watching movies. i dont know what to say more.",
    },
    "weakness": {
        "strong": "My biggest weakness has been public speaking. In my second year I froze during a seminar, so "
                  "I decided to fix it. I joined the college Toastmasters club and volunteered to present our "
                  "team's project at every review. Over the last year I have given eight presentations, and in "
                  "the final review our guide said mine was the clearest. I still prepare more than others, but "
                  "I now enjoy presenting.",
        "average": "I sometimes take too much time to finish my work because I want everything to be correct. "
                   "I am trying to manage my time better by making a to-do list every day.",
        "weak": "I don't have any weakness. I am a perfectionist and I always do my work properly.",
    },
    "challenge": {
        "strong": "During my final-year project, our data was messy and two weeks before the review our model "
                  "accuracy was only 55%. As the team lead, my task was to get it ready on time. I split the work: "
                  "I cleaned the data and removed duplicates while my teammates tested new features, and I planned "
                  "daily 15-minute check-ins. As a result, accuracy improved to 81% and we finished two days early. "
                  "I learned that breaking a big problem into small daily goals works.",
        "average": "In my project we faced many problems with the code. We had errors and the deadline was near. "
                   "We worked hard and asked our professor for help. Finally we completed the project and got "
                   "good marks.",
        "weak": "I never faced any big challenge. Everything was fine in college.",
    },
    "hire": {
        "strong": "You should hire me because my skills match this role. The job needs Python, SQL and "
                  "problem solving: I have used Python and SQL in three projects, including a sales dashboard "
                  "used by 40 students in our college fest. During my internship I learned a new tool, Power BI, "
                  "in one week and delivered the report on time. I will bring the same quick learning and "
                  "ownership to your team.",
        "average": "I am a quick learner and a team player. I know Java and Python and I can learn whatever the "
                   "company needs. I will work hard for the company.",
        "weak": "Because I need this job and the salary is good. My family wants me to get a job soon.",
    },
    "company": {
        "strong": "I want to join your company because of its strong training programme for freshers and its "
                  "work with banking clients, a domain I enjoyed studying in my database course. Your focus on "
                  "cloud projects also matches my AWS certification, so I can contribute and keep learning. "
                  "I see a long-term career here.",
        "average": "Your company is one of the top IT companies in India. It has good learning opportunities "
                   "and work culture. I want to learn and grow with the company.",
        "weak": "Because it is a big brand name company and the package is good.",
    },
    "five": {
        "strong": "In five years I see myself as a senior developer in this company, leading a small team. In "
                  "the first two years I want to master the tech stack and the client domain, then take ownership "
                  "of modules and mentor new joiners. I want to grow with the company as it grows.",
        "average": "In five years I want to be in a good position in the company with more knowledge.",
        "weak": "I plan to do my MS abroad after two years, so I want some experience first and then go.",
    },
}


def hr_check() -> dict:
    import joblib
    from sentence_transformers import SentenceTransformer

    from interviewready import hr
    from interviewready.communication import TRAITS, feedback, text_features

    st = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
    comm = joblib.load(ROOT / "models" / "comm_model.joblib")

    def embed(t):
        return st.encode(t, normalize_embeddings=True, show_progress_bar=False)

    def eng(text):
        if len(text.split()) < 15:
            return 30
        p = comm.predict(embed([text]), text_features(text)[None, :])[0]
        return feedback(text, dict(zip(TRAITS, p, strict=True))).score100

    rank = {"strong": 2, "average": 1, "weak": 0}
    out, pairs_ok, pairs = {}, 0, 0
    per = {"strong": [], "average": [], "weak": []}
    for qk, ans in SAMPLES.items():
        s = {lv: hr.score_answer(hr.BY_KEY[qk], t, embed, eng(t)).score for lv, t in ans.items()}
        out[qk] = s
        for lv, v in s.items():
            per[lv].append(v)
        for a, b in combinations(s, 2):
            pairs += 1
            pairs_ok += (s[a] > s[b]) == (rank[a] > rank[b])
        print(qk, s, flush=True)
    return {"questions": len(SAMPLES), "answers": 3 * len(SAMPLES), "pairwise_order": round(pairs_ok / pairs, 3),
            "mean_strong": float(np.mean(per["strong"])), "mean_average": float(np.mean(per["average"])),
            "mean_weak": float(np.mean(per["weak"])), "per_question": out}


def main() -> None:
    mpath = REPORTS / "metrics.json"
    allm = json.loads(mpath.read_text()) if mpath.exists() else {}
    allm["adaptive"] = simulate()
    print(allm["adaptive"], flush=True)
    if "--no-hr" not in sys.argv:
        allm["hr"] = hr_check()
    mpath.write_text(json.dumps(allm, indent=1))


if __name__ == "__main__":
    main()
