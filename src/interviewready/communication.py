"""Written-English scoring, trained on the ELLIPSE corpus.

ELLIPSE (Crossley et al., CC BY 4.0) has ~6,500 essays by English language
learners, each scored by trained raters from 1 to 5 on six analytic traits
plus an overall score. We learn those scores from two views of the text:

* a sentence embedding (all-MiniLM-L6-v2), which captures meaning and flow;
* 24 interpretable writing features (sentence length, vocabulary variety,
  spelling error rate, capitalisation, linking words, ...).

Feedback shown to the user is rule-based on the same features, so every tip
points at something concrete in the answer.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np

TRAITS = ["Overall", "Cohesion", "Syntax", "Vocabulary", "Phraseology", "Grammar", "Conventions"]
TRAIT_HELP = {
    "Overall": "overall written English",
    "Cohesion": "how well ideas link together",
    "Syntax": "sentence structure",
    "Vocabulary": "range and accuracy of words",
    "Phraseology": "natural word combinations",
    "Grammar": "grammar accuracy",
    "Conventions": "spelling, capitals and punctuation",
}

LINKERS = {"however", "therefore", "because", "although", "moreover", "furthermore", "also",
           "first", "firstly", "second", "secondly", "finally", "for example", "for instance",
           "as a result", "in addition", "on the other hand", "so", "since", "while", "which",
           "whereas", "thus", "hence", "overall", "in conclusion", "then", "after that"}
FILLERS = {"like", "basically", "actually", "literally", "you know", "kind of", "sort of", "stuff",
           "things", "very very", "and all", "etc"}
INFORMAL = {"gonna", "wanna", "u", "ur", "pls", "plz", "thx", "coz", "cuz", "dont", "cant", "wont",
            "im", "ive", "didnt", "doesnt", "isnt", "lol", "btw", "gotta", "ya", "yeah", "bro"}
WORD = re.compile(r"[A-Za-z']+")
SENT = re.compile(r"(?<=[.!?])\s+|\n+")
FEATURE_NAMES = [
    "n_words_log", "n_sents", "mean_sent_len", "sd_sent_len", "max_sent_len", "ttr100",
    "mean_word_len", "long_word_rate", "spell_err_rate", "lower_i_rate", "lower_start_rate",
    "comma_rate", "end_punct_rate", "linker_rate", "filler_rate", "informal_rate", "repeat_rate",
    "unique_bigram_rate", "apostrophe_rate", "digit_rate", "caps_word_rate", "question_rate",
    "exclaim_rate", "para_count",
]


@lru_cache(maxsize=1)
def _speller():
    from spellchecker import SpellChecker

    sp = SpellChecker(distance=1)
    sp.word_frequency.load_words([
        "python", "sql", "java", "javascript", "html", "css", "api", "apis", "aws", "azure", "git",
        "github", "linkedin", "internship", "hackathon", "chennai", "bengaluru", "bangalore",
        "hyderabad", "pune", "mumbai", "delhi", "kolkata", "coimbatore", "madurai", "kochi",
        "tcs", "infosys", "wipro", "cognizant", "accenture", "hcl", "guvi", "zoho", "btech", "mca",
        "bca", "bsc", "msc", "cgpa", "backend", "frontend", "fullstack", "dataset", "datasets",
        "django", "flask", "react", "nodejs", "mongodb", "mysql", "postgresql", "kubernetes",
        "docker", "devops", "ml", "ai", "nlp", "powerbi", "tableau", "excel", "startup", "startups",
        "teammates", "teammate", "upskill", "upskilling", "onboarding", "workflow", "workflows",
    ])
    return sp


def sentences(text: str) -> list[str]:
    return [s.strip() for s in SENT.split(text.strip()) if s.strip()]


def misspelled(text: str) -> list[str]:
    words = [w.strip("'") for w in WORD.findall(text)]
    cand = [w for w in words if w and w.islower() and len(w) > 2]
    bad = _speller().unknown(cand)
    seen, out = set(), []
    for w in cand:
        if w in bad and w not in seen and w not in INFORMAL:
            seen.add(w)
            out.append(w)
    return out


def _phrase_rate(low: str, phrases: set[str], n_words: int) -> float:
    hits = 0
    for p in phrases:
        hits += len(re.findall(rf"\b{re.escape(p)}\b", low))
    return hits / max(n_words, 1)


def text_features(text: str) -> np.ndarray:
    text = text or ""
    low = text.lower()
    words = WORD.findall(text)
    lw = [w.lower() for w in words]
    n = len(words)
    sents = sentences(text) or [text]
    slen = np.array([len(WORD.findall(s)) for s in sents], dtype=float)
    first100 = lw[:100]
    bigrams = list(zip(lw, lw[1:], strict=False))
    reps = sum(1 for a, b in bigrams if a == b)
    f = [
        np.log1p(n),
        len(sents),
        slen.mean() if len(slen) else 0.0,
        slen.std() if len(slen) else 0.0,
        slen.max() if len(slen) else 0.0,
        len(set(first100)) / max(len(first100), 1),
        np.mean([len(w) for w in words]) if words else 0.0,
        sum(len(w) > 6 for w in words) / max(n, 1),
        len(misspelled(text)) / max(n, 1),
        len(re.findall(r"(?<![A-Za-z'])i(?![A-Za-z'])", text)) / max(n, 1),
        sum(1 for s in sents if s[:1].islower()) / max(len(sents), 1),
        text.count(",") / max(len(sents), 1),
        sum(1 for s in sents if s[-1:] in ".!?") / max(len(sents), 1),
        _phrase_rate(low, LINKERS, n),
        _phrase_rate(low, FILLERS, n),
        sum(w in INFORMAL for w in lw) / max(n, 1),
        reps / max(len(bigrams), 1),
        len(set(bigrams)) / max(len(bigrams), 1),
        text.count("'") / max(n, 1),
        len(re.findall(r"\d", text)) / max(len(text), 1),
        sum(1 for w in words if len(w) > 1 and w.isupper()) / max(n, 1),
        text.count("?") / max(len(sents), 1),
        text.count("!") / max(len(sents), 1),
        max(1, len([p for p in re.split(r"\n\s*\n", text) if p.strip()])),
    ]
    return np.array(f, dtype=float)


def feature_matrix(texts: list[str]) -> np.ndarray:
    return np.vstack([text_features(t) for t in texts])


def truncate_words(text: str, max_words: int) -> str:
    """First whole sentences up to about max_words: mimics a short interview answer."""
    out, count = [], 0
    for s in sentences(text):
        k = len(WORD.findall(s))
        if count and count + k > max_words:
            break
        out.append(s)
        count += k
    return " ".join(out)


@dataclass
class CommModel:
    """Per-trait ridge regressors on [embedding, scaled writing features]."""

    scaler: object = None
    models: dict = field(default_factory=dict)
    meta: dict = field(default_factory=dict)

    def _x(self, emb: np.ndarray, feats: np.ndarray) -> np.ndarray:
        return np.hstack([emb, self.scaler.transform(feats)])

    def predict(self, emb: np.ndarray, feats: np.ndarray) -> np.ndarray:
        x = self._x(emb, feats)
        out = np.column_stack([self.models[t].predict(x) for t in TRAITS])
        return np.clip(out, 1.0, 5.0)


@dataclass
class Feedback:
    scores: dict  # trait -> 1..5
    score100: int
    tips: list[str]
    good: list[str]
    misspelled: list[str]
    words: int


# Examiner bands → 0-100. ELLIPSE 3.0 = "adequate", 3.5 = "clear, few errors", 4.0+ = "strong";
# for placement writing an adequate answer should sit near the pass line, a clear one well above it.
BAND_X = (1.0, 2.0, 3.0, 3.5, 4.0, 5.0)
BAND_Y = (0, 20, 55, 72, 85, 100)


def to100(score_1_5: float) -> int:
    return int(round(float(np.interp(float(score_1_5), BAND_X, BAND_Y))))


def feedback(text: str, scores: dict) -> Feedback:
    words = WORD.findall(text)
    n = len(words)
    sents = sentences(text) or [text]
    slen = [len(WORD.findall(s)) for s in sents]
    low = text.lower()
    tips, good = [], []
    bad = misspelled(text)
    if n < 40:
        tips.append(f"Your answer is short ({n} words). Aim for 60–150 words: a point, an example, a result.")
    elif n > 250:
        tips.append(f"Your answer is long ({n} words). Interviewers prefer crisp answers under 200 words.")
    else:
        good.append(f"Good length ({n} words).")
    if bad:
        tips.append("Check spelling: " + ", ".join(bad[:8]) + ("…" if len(bad) > 8 else "") + ".")
    else:
        good.append("No spelling mistakes found.")
    if re.search(r"(?<![A-Za-z'])i(?![A-Za-z'])", text):
        tips.append("Write 'I' as a capital letter.")
    if any(s[:1].islower() for s in sents):
        tips.append("Start every sentence with a capital letter.")
    long_s = [k for k in slen if k > 35]
    if long_s:
        tips.append(f"{len(long_s)} sentence(s) are over 35 words. Split them; short sentences sound confident.")
    if sum(1 for s in sents if s[-1:] not in ".!?") > max(1, len(sents) // 3):
        tips.append("End sentences with a full stop.")
    inf = sorted({w for w in (x.lower() for x in words) if w in INFORMAL})
    if inf:
        tips.append("Avoid chat-style words in interviews: " + ", ".join(inf) + ".")
    fill = [p for p in FILLERS if re.search(rf"\b{re.escape(p)}\b", low)]
    if len(fill) >= 2:
        tips.append("Cut filler words: " + ", ".join(sorted(fill)) + ".")
    link = _phrase_rate(low, LINKERS, n)
    if n >= 40 and link < 0.02:
        tips.append("Link your ideas with words like 'because', 'for example', 'as a result'.")
    elif link >= 0.03:
        good.append("Ideas are linked well (because / for example / as a result).")
    ttr = len({w.lower() for w in words[:100]}) / max(min(n, 100), 1)
    if n >= 40 and ttr < 0.5:
        tips.append("You repeat the same words a lot; try varied vocabulary.")
    elif n >= 40 and ttr > 0.65:
        good.append("Varied vocabulary.")
    weakest = min((t for t in TRAITS if t != "Overall"), key=lambda t: scores[t])
    tips.append(f"Focus area: {weakest.lower()} ({TRAIT_HELP[weakest]}).")
    return Feedback(scores=scores, score100=to100(scores["Overall"]), tips=tips, good=good,
                    misspelled=bad, words=n)
