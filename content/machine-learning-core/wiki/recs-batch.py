"""One batch of the tiny two-tower model: four watches, each user's chances over the four videos of the batch. The
right video is on the diagonal, and the other three are the wrong answers; the loss of a row is minus the log of its
diagonal."""

import math
import random

from visuals import column, grid, matrix, still


# A tiny two-tower model, really trained here. Clipmere's real one has 20 million videos; this one has 40, 10 in each of
# 4 topics, and users of 4 kinds. The user tower takes only the topic a user watched most last week, the video tower
# only the video's id: each is a table of vectors of 6 numbers. Everything about who watches what is made up.
TOPICS = ["cooking", "football", "music", "science"]
PER = 10  # videos a topic; the first of each is its hit
VIDEOS = len(TOPICS) * PER
HARMONIC = sum(1 / r for r in range(1, PER + 1))
OWN = 0.8  # a user watches their own topic 8 times in 10; inside a topic the r-th video is watched in proportion to 1/r
BATCH, SIZE, STEPS, RATE = 16, 6, 800, 0.5
SEED = 5  # a typical one of the seeds 0 to 29: see the numbers below


def truth(kind):
    """The real chance that a user of this kind watches each of the 40 videos next."""
    return [(OWN if j // PER == kind else (1 - OWN) / 3) * (1 / (j % PER + 1)) / HARMONIC for j in range(VIDEOS)]


TRUTH = [truth(k) for k in range(len(TOPICS))]


def watches(rng, n):
    """(the user's kind, the video watched) for n watches."""
    found = []
    for _ in range(n):
        kind = rng.randrange(len(TOPICS))
        found.append((kind, rng.choices(range(VIDEOS), TRUTH[kind])[0]))
    return found


def train(rows, correct, seed):
    """Each step takes 16 watches; for the i-th, the softmax of its user's vector against the 16 videos of the batch is
    pushed toward its own video, and the other 15 are the wrong answers. Corrected, each video's score has the log of
    how many times it is expected in a batch taken away, so a video in many batches is not pushed down too often."""
    rng = random.Random(seed)
    users = [[rng.gauss(0, 0.1) for _ in range(SIZE)] for _ in TOPICS]
    items = [[rng.gauss(0, 0.1) for _ in range(SIZE)] for _ in range(VIDEOS)]
    count = [0] * VIDEOS
    for _, j in rows:
        count[j] += 1
    expected = [BATCH * c / len(rows) for c in count]  # times in a batch of 16, on average
    for _ in range(STEPS):
        batch = rng.sample(rows, BATCH)
        us, vs = [users[k] for k, _ in batch], [items[j] for _, j in batch]
        minus = [math.log(expected[j]) if correct else 0.0 for _, j in batch]
        gu = [[0.0] * SIZE for _ in batch]
        gv = [[0.0] * SIZE for _ in batch]
        for i in range(BATCH):
            scores = [sum(a * b for a, b in zip(us[i], vs[j])) - minus[j] for j in range(BATCH)]
            top = max(scores)
            e = [math.exp(s - top) for s in scores]
            total = sum(e)
            for j in range(BATCH):
                g = e[j] / total - (1 if j == i else 0)
                for d in range(SIZE):
                    gu[i][d] += g * vs[j][d]
                    gv[j][d] += g * us[i][d]
        for i, (k, j) in enumerate(batch):
            for d in range(SIZE):
                users[k][d] -= RATE * gu[i][d] / BATCH
                items[j][d] -= RATE * gv[i][d] / BATCH
    return users, items


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def softmax(scores):
    top = max(scores)
    e = [math.exp(s - top) for s in scores]
    return [x / sum(e) for x in e]


TRAINING = watches(random.Random(100 + SEED), 4000)  # last week's watches
LATER = watches(random.Random(200 + SEED), 2000)  # the next day's, which trained nothing


def recall(score, k=5):
    """The share of the next day's watches whose video is among the user's first 5."""
    return sum(j in sorted(range(VIDEOS), key=lambda x: -score(kind, x))[:k] for kind, j in LATER) / len(LATER)

users, items = train(TRAINING, True, 300 + SEED)  # corrected, as in recs-popular.py
HITS = [k * PER for k in range(len(TOPICS))]  # a batch of four watches: each kind of user watched its topic's hit
CHANCES = [[round(c, 2) for c in softmax([dot(users[k], items[j]) for j in HITS])] for k in range(len(TOPICS))]
LOSSES = [round(-math.log(CHANCES[k][k]), 2) for k in range(len(TOPICS))]
assert all(row[k] == max(row) for k, row in enumerate(CHANCES))  # each user's own video has the most
FIRST = CHANCES[0][0]
assert (FIRST, LOSSES[0]) == (0.82, 0.2)  # the loss from the chance as printed

still(
    f"The batch's videos are each topic's hit; the diagonal is right. Row 1: {FIRST}, loss {LOSSES[0]:.2f}.",
    column(
        matrix(
            grid(
                CHANCES,
                "chance",
                rows=["cook", "football", "music", "science"],
                cols=["pasta", "goals", "drums", "planets"],
                scale=(0, 1),
                done=[(k, k) for k in range(len(TOPICS))],
                key=True,
            )
        ),
        title="Users (rows), each topic's hit",
    ),
)
