"""Chunk size, run: Tidewell's leave policy cut into sentences, into sections with their heading,
and kept whole, and the same question searched with BM25 in each."""

import math

from visuals import records, step

POLICY = [
    ("Booking leave", ["Book leave in the app 2 weeks ahead.", "Your manager answers within 3 days."]),
    ("Annual leave", ["Full-time staff get 25 days a year.", "Unused days carry over to next year: 8 at most.", "Use them by 31 March."]),
    ("Sick leave", ["Tell your manager before 9:00 on the first day.", "From day 4, send a doctor's note."]),
    ("Time off in lieu", ["Overtime hours can be taken as time off.", "Up to 3 days carry over to next year.", "Use them by 31 March."]),
]
QUESTION = "How many days of annual leave carry over?"
K1, B = 1.2, 0.75


def words(text):
    """Lower case, punctuation off; no stemming, so "day" and "days" are two words."""
    return [w.strip(",:.?").lower() for w in text.split()]


def bm25(question, chunks):
    """Okapi BM25 with Lucene's idf, over the chunks given: their scores, highest first."""
    docs = [words(c) for c in chunks]
    mean = sum(map(len, docs)) / len(docs)
    scored = []
    for chunk, doc in zip(chunks, docs):
        score = 0.0
        for w in set(words(question)):
            n = sum(w in d for d in docs)
            f = doc.count(w)
            if f:
                idf = math.log(1 + (len(docs) - n + 0.5) / (n + 0.5))
                score += idf * f * (K1 + 1) / (f + K1 * (1 - B + B * len(doc) / mean))
        scored.append((score, chunk))
    return sorted(scored, key=lambda s: -s[0])


sentences = [s for _, lines in POLICY for s in lines]
sections = [f"{head}. " + " ".join(lines) for head, lines in POLICY]
by_sentence = bm25(QUESTION, sentences)
by_section = bm25(QUESTION, sections)
whole = bm25(QUESTION, [" ".join(sections)])
assert len(sentences) == 10 and len(sections) == 4
assert by_sentence[0][1] == "Up to 3 days carry over to next year."  # from Time off in lieu
assert by_sentence[1][1] == "Unused days carry over to next year: 8 at most."
assert [round(x, 2) for x, _ in by_sentence[:2]] == [3.54, 3.37]
assert by_section[0][1].startswith("Annual leave.") and [round(x, 2) for x, _ in by_section[:2]] == [3.26, 1.59]
WORDS = sum(len(words(c)) for c in sentences)
assert WORDS == 74

SHORT = {
    "Up to 3 days carry over to next year.": "Up to 3 days carry over",
    "Unused days carry over to next year: 8 at most.": "Unused days carry… 8",
    "Book leave in the app 2 weeks ahead.": "Book leave 2 weeks ahead",
    "Your manager answers within 3 days.": "Manager answers in 3 days",
}


def lines(head):
    return next(len(ls) for h, ls in POLICY if h == head)


def picture(rows, now=None, bad=None, done=None):
    return records(["#", "chunk", "BM25"], rows, focus="BM25", now=now, bad=bad, done=done)


step(
    f"The leave policy: 4 sections, {WORDS} words. Asked: “How many days of annual leave carry over?”",
    picture([["…", f"{head} ({lines(head)})", "…"] for head, _ in POLICY]),
)
step(
    "By sentence: “Up to 3 days” comes first. It is from Time off in lieu, and no longer says so.",
    picture([[i, SHORT[c], f"{x:.2f}"] for i, (x, c) in enumerate(by_sentence[:4], 1)], now=0),
)
step(
    "By section, each with its heading: Annual leave comes first, and holds the answer, 8 days.",
    picture([[i, f"{c.split('.')[0]} ({lines(c.split('.')[0])})", f"{x:.2f}"] for i, (x, c) in enumerate(by_section, 1)], done=0),
)
step(
    "Kept whole, it is one chunk: found for any question on leave, with the answer 1 line of 10.",
    picture([[1, "whole policy (10)", f"{whole[0][0]:.2f}"]] + [["–", "no other chunk", "–"]] * 3, now=0),
)
