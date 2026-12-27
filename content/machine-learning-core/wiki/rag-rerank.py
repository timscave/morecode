"""Two stages: BM25 finds 50 chunks of 200 fast, and a reranker, which reads the question and each
chunk together, keeps 5. BM25 is run; the reranker's scores are made up, as no model runs here."""

import math
import random

from visuals import records, step

QUESTION = "E-417 on an Aurora 7, fan stops"
KEY = {
    "bulletin 31": "Aurora 9 shows E-417 when its defrost sensor fails: fit TW-30418",
    "bulletin 44": "Aurora 7 only: E-417 means the outdoor motor overheated. Check the motor fuse",
    "manual A9 §7": "Aurora 9 fault codes: E-412 low pressure, E-417 defrost sensor, E-430 fan",
    "note 58801": "E-417 on an Aurora 9, fan stops in frost, fitted a new defrost sensor",
    "note 60412": "Aurora 7 fan stops at noon, cleaned the grille",
}
rng = random.Random(7)
MODELS = ["Aurora 5", "Aurora 7", "Aurora 9", "Breeze 12", "Breeze 16"]
FIXES = ["topped up the system", "replaced the pump", "reset the controller", "cleared the drain", "tightened the valve", "fitted a new board"]
NOTES = {f"note {40000 + i}": f"E-{rng.randint(401, 440)} on the {rng.choice(MODELS)}, {rng.choice(FIXES)}" for i in range(195)}
CHUNKS = KEY | NOTES
K1, B = 1.2, 0.75


def words(text):
    return [w.strip(",:.").lower() for w in text.split()]


def bm25(question, chunks):
    docs = {name: words(t) for name, t in chunks.items()}
    mean = sum(map(len, docs.values())) / len(docs)
    has = {w: sum(w in d for d in docs.values()) for w in set(words(question))}
    scores = {}
    for name, doc in docs.items():
        score = 0.0
        for w, n in has.items():
            f = doc.count(w)
            if f:
                score += math.log(1 + (len(docs) - n + 0.5) / (n + 0.5)) * f * (K1 + 1) / (f + K1 * (1 - B + B * len(doc) / mean))
        scores[name] = score
    return sorted(chunks, key=lambda n: -scores[n]), scores


first, scores = bm25(QUESTION, CHUNKS)
found = first[:50]
SHOWN = first[:6]
assert SHOWN[:4] == ["note 58801", "note 60412", "manual A9 §7", "bulletin 44"] and len(found) == 50
assert round(scores[SHOWN[4]], 2) == round(scores[SHOWN[5]], 2) == 3.48  # a tie, kept in the order of the chunks

# Made up: what a reranker reading the question with each chunk might give. The 44 not shown get less than 0.2.
RERANK = {"bulletin 44": 0.94, "note 60412": 0.61, "note 58801": 0.32, "manual A9 §7": 0.27, SHOWN[4]: 0.22, SHOWN[5]: 0.21}
kept = sorted(SHOWN, key=lambda n: -RERANK[n])[:5]
assert kept[0] == "bulletin 44" and kept.index("note 58801") == 2 and len(kept) == 5


def picture(order, scored=False, now=None, done=None):
    rows = [[first.index(n) + 1, n, f"{RERANK[n]:.2f}" if scored else "…"] for n in order]
    return records(["BM25 #", "chunk", "reranker"], rows, focus="reranker" if scored else "BM25 #", now=now, done=done)


step("BM25 finds 50 of 200 chunks fast. Its first 6: the answer, bulletin 44 for the Aurora 7, is 4th.", picture(SHOWN, now=3))
step("A reranker reads the question with each of the 50 chunks, and scores each (scores made up).", picture(SHOWN, scored=True, now=[0, 1, 2, 3, 4, 5]))
step("Sorted by its score: bulletin 44 first. The note about an Aurora 9, 1st by words, is 3rd.", picture(kept + [SHOWN[5]], scored=True, now=0))
step("The first 5 go into the prompt; the other 45 don't, so the model reads 5 chunks, not 50.", picture(kept + [SHOWN[5]], scored=True, done=[0, 1, 2, 3, 4]))
