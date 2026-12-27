"""Words and vectors on the same question: BM25 finds the fault code, a vector search on made-up
vectors finds the meaning, and reciprocal rank fusion merges the two lists by rank."""

import math
import re

from visuals import records, step

# Eight of Tidewell's chunks, each with a made-up vector of 3 numbers.
CHUNKS = {
    "bulletin 31": ("Aurora 9 shows E-417 when its defrost sensor fails: fit TW-30418", (0.7, 0.3, 0.3)),
    "manual A9 §7": ("Aurora 9 fault codes: E-412 low pressure, E-417 defrost sensor, E-430 fan", (0.3, 0.6, 0.4)),
    "note 58213": ("outdoor unit iced over and stopped, defrost sensor loose, refitted", (0.9, 0.1, 0.2)),
    "note 61007": ("ice on the coil in the cold snap, kept cutting out, cleared the drain", (0.9, 0.1, 0.35)),
    "manual A9 §4": ("in cold weather the unit melts ice off its coil every 40 to 90 minutes", (0.7, 0.0, 0.4)),
    "note 47750": ("E-412 on an Aurora 9, low pressure, leak at the valve, refilled", (0.2, 0.7, 0.2)),
    "note 52290": ("fan noisy at night, balanced the blade", (0.1, 0.3, 0.9)),
    "leave §2": ("full-time staff get 25 days of leave a year", (0.0, 0.1, 0.1)),
}
QUESTION = "E-417, frozen solid"  # as an engineer types it on a roof
QUESTION_VECTOR = (0.9, 0.2, 0.2)  # made up, near the notes about ice
K1, B, C = 1.2, 0.75, 60  # BM25's usual settings, and RRF's constant


def words(text):
    """Cut at spaces, so a code such as E-417 stays one word."""
    return [w.strip(",:.").lower() for w in text.split()]


def words_cut_at_hyphens(text):
    """What a tokenizer that cuts at every hyphen gives: E-417 becomes e and 417."""
    return [w.lower() for w in re.findall(r"[A-Za-z0-9]+", text)]


def bm25(question, texts, words=words):
    """Okapi BM25, with the idf Lucene uses: rare words count more, and long chunks a little less."""
    docs = {name: words(t) for name, t in texts.items()}
    mean = sum(map(len, docs.values())) / len(docs)
    scores = {}
    for name, doc in docs.items():
        score = 0.0
        for w in set(words(question)):
            n = sum(w in d for d in docs.values())
            f = doc.count(w)
            if f:
                idf = math.log(1 + (len(docs) - n + 0.5) / (n + 0.5))
                score += idf * f * (K1 + 1) / (f + K1 * (1 - B + B * len(doc) / mean))
        scores[name] = score
    return scores


def cosine(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))


word_scores = bm25(QUESTION, {n: t for n, (t, _) in CHUNKS.items()})
vector_scores = {n: cosine(QUESTION_VECTOR, v) for n, (_, v) in CHUNKS.items()}
by_words = sorted((n for n in CHUNKS if word_scores[n] > 0), key=lambda n: -word_scores[n])
by_vectors = sorted(CHUNKS, key=lambda n: -vector_scores[n])
assert by_words == ["bulletin 31", "manual A9 §7"]  # no chunk has "frozen" or "solid"
assert [round(word_scores[n], 2) for n in by_words] == [1.29, 1.25]
assert by_vectors[:5] == ["note 58213", "note 61007", "bulletin 31", "manual A9 §4", "manual A9 §7"]
assert [round(vector_scores[n], 2) for n in by_vectors[:5]] == [0.99, 0.98, 0.97, 0.93, 0.64]

# Cut at the hyphen, the manual's three codes each add an "e", and it comes before the bulletin.
cut = bm25(QUESTION, {n: t for n, (t, _) in CHUNKS.items()}, words=words_cut_at_hyphens)
assert [(n, round(cut[n], 2)) for n in sorted((n for n in cut if cut[n] > 0), key=lambda n: -cut[n])] == [
    ("manual A9 §7", 2.58),
    ("bulletin 31", 2.16),
    ("note 47750", 0.92),
]


def rrf(*lists, top=5):
    """Each list gives a chunk 1 / (C + its rank there), ranks from 1; the sums decide."""
    found = {}
    for ranked in lists:
        for rank, name in enumerate(ranked[:top], 1):
            found[name] = found.get(name, 0) + 1 / (C + rank)
    return sorted(found, key=lambda n: -found[n]), found


merged, fused = rrf(by_words, by_vectors)
assert merged == ["bulletin 31", "manual A9 §7", "note 58213", "note 61007", "manual A9 §4"]
assert round(fused["bulletin 31"], 4) == round(1 / 61 + 1 / 63, 4) == 0.0323


def table(word=False, vector=False, fusion=False, focus=None, now=None):
    def rank(name, ranked):
        return str(ranked.index(name) + 1) if name in ranked[:5] else "–"

    rows = [
        [name, rank(name, by_words) if word else "…", rank(name, by_vectors) if vector else "…", f"{fused[name]:.4f}" if fusion else "…"]
        for name in merged
    ]
    return records(["chunk", "BM25", "vector", "RRF"], rows, focus=focus, now=now)


step("“E-417, frozen solid”. **BM25** scores the words: only bulletin 31 and manual A9 §7 have E-417.", table(word=True, focus="BM25", now=[0, 1]))
step("**Vectors** (made up) rank by meaning: the notes about ice first. To them E-417 is just a word.", table(word=True, vector=True, focus="vector", now=[2, 3]))
step("**RRF** adds 1 / (60 + rank) from each list: bulletin 31, 1st and 3rd, gets 1/61 + 1/63 = 0.0323.", table(word=True, vector=True, fusion=True, focus="RRF", now=0))
step("The merged list has the fault code and the meaning: bulletin 31 says to fit sensor TW-30418.", table(word=True, vector=True, fusion=True, focus="RRF", now=[0, 1, 2, 3, 4]))
