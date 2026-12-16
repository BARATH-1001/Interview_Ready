"""Verbal ability: the multiple-choice half of the communication round.

Error spotting, fill in the blank, synonyms and antonyms, sentence
improvement and word order, in the style of TCS NQT / AMCAT / Infosys verbal
sections. Every item is hand-checked; the explanation says why.
"""

from __future__ import annotations

import random

from .bank import Question, mcq

# (level, topic, question, answer, wrong, explanation)
ITEMS = [
    # fill in the blank: articles, prepositions, tenses
    (1, "Fill in the blank", "She is ___ honest employee.", "an", ["a", "the", "no article"],
     "'Honest' starts with a vowel sound (silent h), so use 'an'."),
    (1, "Fill in the blank", "The meeting is ___ Monday ___ 10 a.m.", "on, at", ["in, at", "at, on", "on, in"],
     "Days take 'on'; clock times take 'at'."),
    (1, "Fill in the blank", "He ___ to the office every day by metro.", "goes", ["go", "going", "gone"],
     "Third-person singular in the simple present takes -es: he goes."),
    (1, "Fill in the blank", "I have been working here ___ 2022.", "since", ["for", "from", "by"],
     "'Since' with a starting point; 'for' with a duration."),
    (2, "Fill in the blank", "If I ___ the job offer, I will move to Bengaluru.", "get", ["got", "will get", "would get"],
     "First conditional: if + present simple, will + verb."),
    (2, "Fill in the blank", "Neither the manager nor the team members ___ aware of the change.", "were",
     ["was", "is", "has been"], "With 'neither…nor', the verb agrees with the nearer subject (members → were)."),
    (2, "Fill in the blank", "By the time we reached the station, the train ___.", "had left",
     ["has left", "left", "was leaving"], "An earlier past action uses the past perfect."),
    (2, "Fill in the blank", "She is good ___ solving problems.", "at", ["in", "on", "for"],
     "The fixed phrase is 'good at'."),
    (3, "Fill in the blank", "Hardly ___ the presentation when the power went off.", "had he started",
     ["he had started", "did he started", "he started"], "'Hardly' at the start inverts: hardly had he started."),
    (3, "Fill in the blank", "The data ___ collected from 500 students.", "were",
     ["was been", "are been", "have"], "Formal usage treats 'data' as plural: the data were collected."),
    (3, "Fill in the blank", "I would rather you ___ the report today.", "submitted",
     ["submit", "will submit", "have submitted"], "'Would rather + subject' takes the past form for a present wish."),
    # error spotting
    (1, "Error spotting", "Find the error: (A) Each of the students / (B) have submitted / (C) the assignment / (D) No error",
     "B", ["A", "C", "D"], "'Each' is singular: each of the students has submitted."),
    (1, "Error spotting", "Find the error: (A) He did not / (B) went to / (C) college yesterday / (D) No error",
     "B", ["A", "C", "D"], "After 'did not' use the base verb: did not go."),
    (2, "Error spotting", "Find the error: (A) One of my friend / (B) works at / (C) Infosys in Mysuru / (D) No error",
     "A", ["B", "C", "D"], "'One of' takes a plural noun: one of my friends."),
    (2, "Error spotting", "Find the error: (A) I have been working / (B) in this company / (C) since three years / (D) No error",
     "C", ["A", "B", "D"], "Use 'for' with a duration: for three years."),
    (2, "Error spotting", "Find the error: (A) The team have / (B) discussed about / (C) the new project / (D) No error",
     "B", ["A", "C", "D"], "'Discuss' takes no 'about': discussed the new project."),
    (3, "Error spotting", "Find the error: (A) Scarcely had she / (B) left the room / (C) than the phone rang / (D) No error",
     "C", ["A", "B", "D"], "'Scarcely' pairs with 'when', not 'than'."),
    (3, "Error spotting", "Find the error: (A) The number of applicants / (B) have increased / (C) this year / (D) No error",
     "B", ["A", "C", "D"], "'The number of' is singular: has increased."),
    (3, "Error spotting", "Find the error: (A) Being a rainy day, / (B) the event / (C) was postponed / (D) No error",
     "A", ["B", "C", "D"], "Dangling participle: 'It being a rainy day' or 'As it was a rainy day'."),
    # synonyms / antonyms
    (1, "Vocabulary", "Choose the word closest in meaning to DILIGENT.", "Hard-working", ["Lazy", "Clever", "Polite"],
     "Diligent means careful and hard-working."),
    (1, "Vocabulary", "Choose the opposite of EXPAND.", "Contract", ["Increase", "Extend", "Spread"],
     "Expand means grow larger; contract means grow smaller."),
    (1, "Vocabulary", "Choose the word closest in meaning to ACCURATE.", "Correct", ["Quick", "Rough", "Rare"],
     "Accurate means correct and exact."),
    (2, "Vocabulary", "Choose the word closest in meaning to CANDID.", "Frank", ["Hidden", "Shy", "Careful"],
     "Candid means honest and direct."),
    (2, "Vocabulary", "Choose the opposite of FRUGAL.", "Extravagant", ["Thrifty", "Careful", "Simple"],
     "Frugal means careful with money; extravagant means wasteful."),
    (2, "Vocabulary", "Choose the word closest in meaning to MITIGATE.", "Reduce", ["Increase", "Delay", "Ignore"],
     "Mitigate means make less severe."),
    (3, "Vocabulary", "Choose the word closest in meaning to UBIQUITOUS.", "Found everywhere",
     ["Very rare", "Extremely old", "Hard to see"], "Ubiquitous means present everywhere."),
    (3, "Vocabulary", "Choose the opposite of EPHEMERAL.", "Permanent", ["Short-lived", "Fragile", "Sudden"],
     "Ephemeral means lasting a very short time."),
    (3, "Vocabulary", "Choose the word closest in meaning to PRAGMATIC.", "Practical",
     ["Idealistic", "Careless", "Talkative"], "Pragmatic means dealing with things practically."),
    # sentence improvement
    (1, "Sentence improvement", "Improve: 'He is more smarter than his brother.'", "He is smarter than his brother.",
     ["He is most smarter than his brother.", "He is more smart then his brother.", "No improvement"],
     "'Smarter' is already comparative; do not add 'more'."),
    (2, "Sentence improvement", "Improve: 'Kindly revert back at the earliest.'", "Kindly reply at the earliest.",
     ["Kindly revert back soon.", "Kindly reverting back at the earliest.", "No improvement"],
     "'Revert back' is redundant; in standard English 'reply' is clearer."),
    (2, "Sentence improvement", "Improve: 'I am having two years of experience.'", "I have two years of experience.",
     ["I am have two years of experience.", "I having two years of experience.", "No improvement"],
     "'Have' (possess) is not used in the continuous form."),
    (3, "Sentence improvement", "Improve: 'The reason why he left is because he got a better offer.'",
     "He left because he got a better offer.",
     ["The reason why he left is due to he got a better offer.", "The reason he left is because of got a better offer.",
      "No improvement"], "'The reason… is because' is redundant."),
    # word order / para-jumble (short)
    (2, "Sentence order", "Arrange into a sentence: P: the interview / Q: was cleared / R: by Priya / S: in the first attempt",
     "PQRS", ["RPQS", "QPRS", "PRSQ"], "The interview was cleared by Priya in the first attempt."),
    (3, "Sentence order", "Arrange: P: As a result, the app crashed less. / Q: The team found a memory leak. "
     "/ R: Users reported frequent crashes. / S: They fixed it in the next release.", "RQSP",
     ["QRSP", "RSQP", "PRQS"], "Problem (R) → cause (Q) → fix (S) → result (P)."),
    # reading inference
    (2, "Reading", "'Although the course is free, learners must complete every quiz to earn the certificate.' "
     "What can you conclude?", "The certificate needs all quizzes done.",
     ["The course costs money.", "Quizzes are optional.", "The certificate is paid."],
     "The sentence says quizzes are required for the certificate."),
    (3, "Reading", "'Only candidates who clear the coding round are invited to the technical interview.' "
     "Arjun was invited to the technical interview. What follows?", "Arjun cleared the coding round.",
     ["Arjun will get the job.", "Arjun skipped the coding round.", "Nothing can be said."],
     "Being invited requires clearing the coding round."),
]


def make(rng: random.Random, level: int, topic: str | None = None) -> Question:
    pool = [i for i in ITEMS if i[0] == level and (topic is None or i[1] == topic)]
    if not pool:
        pool = [i for i in ITEMS if topic is None or i[1] == topic]
    lv, tp, text, ans, wrong, why = rng.choice(pool)
    opts, k = mcq(rng, ans, list(wrong), str)
    if tp == "Error spotting":  # keep A, B, C, D in order
        opts = sorted(opts)
        k = opts.index(ans)
    return Question("communication", tp, lv, text, opts, k, why)


TOPICS = sorted({i[1] for i in ITEMS})

WRITING_PROMPTS = [
    ("email", "Write a short email to your team lead asking for one day of leave next Friday for a family function.",
     ("asking for one day of leave", "the date of the leave", "the reason for the leave",
      "work handover or availability", "polite greeting and closing")),
    ("explain", "Explain what 'cloud computing' is to a friend who is not from a technical background.",
     ("cloud means using computers and storage over the internet", "a simple everyday example",
      "a benefit such as saving cost or accessing from anywhere")),
    ("opinion", "Should colleges make internships compulsory for engineering students? Give your opinion with reasons.",
     ("a clear opinion yes or no", "a reason with an example", "a second reason or the other side",
      "a conclusion")),
    ("describe", "Describe your hometown to a new colleague who has never been there.",
     ("where the place is", "what it is known for", "a personal detail or favourite thing")),
    ("situation", "Your teammate keeps missing deadlines and it affects your work. What would you say to them?",
     ("talking privately and politely", "explaining the impact on the work", "offering help or a plan",
      "agreeing on next steps")),
]
