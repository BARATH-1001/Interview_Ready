"""HR interview questions and a transparent answer scorer.

There is no public dataset of HR answers with trustworthy interviewer
ratings, so this scorer is a rubric, not a trained model. Each part is
something an Indian campus HR panel actually checks:

* relevance  - does the answer cover what the question is really asking?
               (sentence-embedding similarity to the question's key points)
* structure  - STAR (Situation, Task, Action, Result) for story questions,
               point + example for the others
* specifics  - numbers, named projects, tools and results instead of claims
* confidence - few hedges ("I think maybe", "not sure"), owns actions ("I")
* english    - the trained communication model (see communication.py)
* red flags  - answers that commonly fail HR rounds (salary-first, blaming
               others, "no weakness", ...) cost points and are explained
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np

from .communication import WORD, sentences


@dataclass(frozen=True)
class HRQuestion:
    key: str
    text: str
    kind: str  # "story" (STAR) or "pitch"
    points: tuple[str, ...]  # what a good answer covers
    flags: tuple[tuple[str, str], ...]  # (regex, why it hurts)
    tip: str


GENERAL_FLAGS = (
    (r"\b(hate|boring|useless|stupid|worst)\b", "Negative words sound bitter in an interview."),
    (r"\b(my|the) (manager|teacher|professor|team|college) (was|were) (bad|useless|lazy|rude)",
     "Blaming others is a red flag; talk about what you did."),
    (r"\bi (don'?t|do not) know\b", "Avoid 'I don't know'; say what you would do to find out."),
)

QUESTIONS = [
    HRQuestion(
        "intro", "Tell me about yourself.", "pitch",
        ("my education degree college and specialisation",
         "technical skills and projects I have built",
         "an internship, achievement or result with numbers",
         "the role I am applying for and why I fit it"),
        ((r"\b(father|mother|brother|sister|family)\b.*\b(name|works|is a)\b",
          "Skip family details; HR wants your professional story."),
         (r"\bmy hobbies are\b", "Keep hobbies brief and at the end, if at all.")),
        "Use present → past → future: who you are now, what you have done, why this role.",
    ),
    HRQuestion(
        "hire", "Why should we hire you?", "pitch",
        ("skills that match the job requirements",
         "proof from a project, internship or achievement",
         "how I will add value to the team and company",
         "willingness to learn quickly"),
        ((r"\b(need|want) (a |this )?job\b", "Say what you bring, not that you need a job."),
         (r"\b(salary|package|money)\b", "Do not bring up salary in this answer.")),
        "Match 2–3 of your strengths to the job, each with proof.",
    ),
    HRQuestion(
        "strength", "What are your strengths?", "pitch",
        ("a specific strength relevant to the job",
         "an example where I used this strength",
         "the result or impact of that example"),
        ((r"\b(hard ?working|honest|sincere)\b(?![^.]*\b(example|when|during|project)\b)",
          "Generic strengths need a concrete example to be believed."),),
        "Name 1–2 strengths and prove each with a short example.",
    ),
    HRQuestion(
        "weakness", "What is your biggest weakness?", "pitch",
        ("a real but not job-breaking weakness",
         "the steps I am taking to improve it",
         "progress I have already made"),
        ((r"\b(no|don'?t have any|not have any) weakness", "Everyone has a weakness; claiming none sounds unaware."),
         (r"\bperfectionist\b", "'Perfectionist' is a cliché; pick something real."),
         (r"\b(lazy|always late|lose (my )?temper|angry)\b", "Pick a weakness that does not hurt the job.")),
        "Real weakness + what you are doing about it + proof of progress.",
    ),
    HRQuestion(
        "challenge", "Tell me about a challenge you faced and how you handled it.", "story",
        ("the situation and why it was difficult",
         "my responsibility or goal in that situation",
         "the specific actions I took",
         "the result and what I learned"),
        (),
        "Use STAR: Situation, Task, Action, Result. Spend most words on Action.",
    ),
    HRQuestion(
        "team", "Describe a time you worked in a team and there was a disagreement.", "story",
        ("the team project and the disagreement",
         "listening to the other person's view",
         "the action I took to resolve it",
         "the outcome for the team"),
        ((r"\b(they|he|she) (was|were) wrong\b", "Focus on how you resolved it, not who was wrong."),),
        "Show you can disagree respectfully and still deliver.",
    ),
    HRQuestion(
        "failure", "Tell me about a time you failed.", "story",
        ("a real failure or mistake I made",
         "taking responsibility for it",
         "what I did to recover or fix it",
         "the lesson and how I apply it now"),
        ((r"\bi (have )?never failed\b", "Claiming you never failed sounds unrealistic."),),
        "Own the mistake, show the fix, share the lesson.",
    ),
    HRQuestion(
        "pressure", "How do you handle pressure and tight deadlines?", "story",
        ("a real example with a deadline",
         "how I planned and prioritised tasks",
         "staying calm and communicating with the team",
         "delivering the result on time"),
        (),
        "Give one real example: how you planned, prioritised and delivered.",
    ),
    HRQuestion(
        "five", "Where do you see yourself in five years?", "pitch",
        ("growing skills in the role I am applying for",
         "taking more responsibility or leading work",
         "growing with this company"),
        ((r"\b(own (startup|business|company)|higher studies|abroad|ms in|mba)\b",
          "Saying you plan to leave (startup, MS, MBA) worries HR about retention."),),
        "Show ambition that fits inside this company.",
    ),
    HRQuestion(
        "company", "Why do you want to join our company?", "pitch",
        ("something specific about the company, its products or clients",
         "learning and training opportunities",
         "how my skills and goals match the company"),
        ((r"\b(salary|package|money|brand name|big company)\b", "Salary or brand alone is a weak reason."),),
        "Mention something specific: their training, domain, clients or values.",
    ),
    HRQuestion(
        "project", "Explain your final-year project.", "pitch",
        ("the problem the project solves",
         "the technologies and tools I used",
         "my own role and contribution",
         "the result, accuracy or impact"),
        (),
        "Problem → your approach and tools → your role → result in numbers.",
    ),
    HRQuestion(
        "relocate", "Are you willing to relocate and work in shifts?", "pitch",
        ("a clear yes or an honest answer",
         "flexibility and adaptability",
         "focus on learning and the role"),
        ((r"\bonly (in|at) (chennai|bengaluru|hyderabad|pune|mumbai|my (home|native))",
          "A hard location condition can cost the offer in mass hiring."),),
        "Be clear and positive; mention adaptability.",
    ),
]
BY_KEY = {q.key: q for q in QUESTIONS}

HEDGES = ("i think maybe", "i guess", "not sure", "kind of", "sort of", "probably i", "i hope",
          "may be i", "i am not that", "i don't know")
STAR_CUES = {
    "situation": r"\b(when|during|in my|while|last year|semester|internship|project|once)\b",
    "task": r"\b(had to|my (role|task|goal|job|responsibility)|was responsible|needed to|target)\b",
    "action": r"\bi (decided|planned|built|created|organi[sz]ed|spoke|talked|learned|fixed|wrote|split|"
              r"divided|prioriti[sz]ed|asked|took|made|started|used|designed|led|worked)\b",
    "result": r"\b(as a result|result|finally|in the end|we (won|delivered|finished|completed)|"
              r"improved|reduced|increased|on time|got|achieved|learned|learnt)\b",
}
TECH = re.compile(r"\b(python|java|sql|c\+\+|javascript|react|django|flask|ml|machine learning|"
                  r"excel|power ?bi|tableau|aws|azure|git|docker|api|database|dashboard|model)\b", re.I)


@dataclass
class HRResult:
    score: int
    parts: dict  # name -> 0..100
    covered: list[str]
    missing: list[str]
    flags: list[str]
    tips: list[str]


def _cos(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return a @ b.T


def score_answer(q: HRQuestion, answer: str, embed, english100: int) -> HRResult:
    """embed(list[str]) -> normalised vectors; english100 from the communication model."""
    text = answer.strip()
    low = text.lower()
    words = WORD.findall(text)
    n = len(words)
    sents = sentences(text) or [text]

    # relevance: each key point is covered if some sentence is close to it
    vecs = embed(list(q.points) + sents + [text])
    pv, sv = vecs[: len(q.points)], vecs[len(q.points):]
    sim = _cos(pv, sv).max(axis=1) if len(sv) else np.zeros(len(q.points))
    covered = [p for p, s in zip(q.points, sim, strict=True) if s >= 0.33]
    missing = [p for p, s in zip(q.points, sim, strict=True) if s < 0.33]
    relevance = float(np.clip((sim.mean() - 0.10) / (0.40 - 0.10), 0, 1)) * 60 + 40 * len(covered) / len(q.points)

    # structure
    if q.kind == "story":
        hits = {k: bool(re.search(p, low)) for k, p in STAR_CUES.items()}
        structure = 100 * sum(hits.values()) / 4
        star_missing = [k.title() for k, v in hits.items() if not v]
    else:
        has_example = bool(re.search(r"\b(for example|for instance|in my|during|when i|i built|"
                                     r"i created|i worked|project|internship)\b", low))
        structure = (50 if len(sents) >= 3 else 25) + (50 if has_example else 0)
        star_missing = []

    # specifics
    nums = bool(re.search(r"\d|\b(two|three|four|five|six|seven|eight|nine|ten|twice|hundred|thousand|"
                          r"percent|lakh|first|top)\b", low))
    tech = len({m.lower() for m in TECH.findall(text)})
    i_rate = len(re.findall(r"\bi\b", low)) / max(n, 1)
    specifics = min(100, 40 * nums + 15 * min(tech, 3) + (25 if i_rate > 0.03 else 0) + (15 if n >= 60 else 0))

    # confidence
    hedges = sum(low.count(h) for h in HEDGES)
    confidence = max(0, 100 - 25 * hedges - (20 if n < 30 else 0))

    # red flags
    flags = []
    for pat, why in q.flags + GENERAL_FLAGS:
        if re.search(pat, low):
            flags.append(why)

    parts = {"Relevance": round(relevance), "Structure": round(structure), "Specifics": round(specifics),
             "Confidence": round(confidence), "English": int(english100)}
    w = {"Relevance": 0.3, "Structure": 0.2, "Specifics": 0.2, "Confidence": 0.1, "English": 0.2}
    total = sum(parts[k] * w[k] for k in w) - 12 * len(flags)
    if n < 25:
        total = min(total, 35)  # one-liners cannot pass an HR round
    score = int(np.clip(round(total), 0, 100))

    tips = [q.tip]
    if missing:
        tips.append("Also cover: " + "; ".join(missing[:2]) + ".")
    if star_missing:
        tips.append("Your story is missing: " + ", ".join(star_missing) + " (STAR).")
    if not nums:
        tips.append("Add a number (marks, users, accuracy, time saved) to make it concrete.")
    if hedges:
        tips.append("Drop hedges like 'I think maybe' or 'not sure'; speak with confidence.")
    if n < 40:
        tips.append("Too short. Strong HR answers are 60–150 words (about 45–90 seconds spoken).")
    return HRResult(score=score, parts=parts, covered=covered, missing=missing, flags=flags, tips=tips)
