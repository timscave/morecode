"""In-batch training pushes a popular video down too often: it is a wrong answer in many batches. Taking away the log
of how many times a video is expected in a batch fixes it. A tiny two-tower model, trained here, shows both."""

import math
import random

from visuals import column, records, still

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

# The counts of a batch of 1,000 watches: a video in 5 watches in 100 is there 50 times, and is subtracted log 50.
COUNTS = [("5 in 100", 0.05), ("1 in 1,000", 0.001), ("1 in 10,000", 0.0001)]
SUBTRACT = [round(math.log(1000 * share), 1) for _, share in COUNTS]
assert [round(1000 * s, 1) for _, s in COUNTS] == [50, 1, 0.1] and SUBTRACT == [3.9, 0.0, -2.3]

popular = [0] * VIDEOS
for _, j in TRAINING:
    popular[j] += 1
plain_u, plain_v = train(TRAINING, False, 300 + SEED)
fixed_u, fixed_v = train(TRAINING, True, 300 + SEED)
RESULTS = {
    "most watched": (recall(lambda kind, x: popular[x]), None),
    "no correction": (recall(lambda kind, x: dot(plain_u[kind], plain_v[x])), softmax([dot(plain_u[0], v) for v in plain_v])[0]),
    "corrected": (recall(lambda kind, x: dot(fixed_u[kind], fixed_v[x])), softmax([dot(fixed_u[0], v) for v in fixed_v])[0]),
    "the truth": (recall(lambda kind, x: TRUTH[kind][x]), TRUTH[0][0]),
}
SHOWN = {name: (f"{r:.2f}", "—" if hit is None else f"{hit:.2f}") for name, (r, hit) in RESULTS.items()}
assert SHOWN == {
    "most watched": ("0.39", "—"),
    "no correction": ("0.42", "0.09"),
    "corrected": ("0.62", "0.26"),
    "the truth": ("0.63", "0.27"),
}
# Over the seeds 0 to 29 (the same code with SEED changed): most watched 0.37 to 0.40; no correction 0.42 in the middle,
# 0.28 to 0.54, its hit 0.06 to 0.12; corrected 0.62 in the middle, 0.60 to 0.64, its hit 0.20 to 0.37; the truth 0.60
# to 0.65, its hit 0.27.

still(
    "In a batch of 1,000, a hit is there 50 times: subtract log 50. The tiny model, corrected: 0.62.",
    column(
        records(["watched", "in 1,000", "subtract"], [[name, f"{1000 * s:g}", f"{d:.1f}".replace("-", "−")] for (name, s), d in zip(COUNTS, SUBTRACT)], now=0),
        title="A batch of 1,000 watches",
    ),
    column(
        records(["tiny model", "recall@5", "hit"], [[name, *SHOWN[name]] for name in SHOWN], now=2),
        title="Scored on the next day",
    ),
)
