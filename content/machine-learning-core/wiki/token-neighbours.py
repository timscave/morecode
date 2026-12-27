"""Word vectors learned from neighbours (skip-gram with negative sampling, in 2 numbers): each word's
vector is pulled towards the words within two places of it in Leafline's text, and pushed away from
a few words picked at random. Words with the same neighbours end up together."""

import math
import random

from visuals import plot, point, step

FRUITING = ["tomato", "pepper", "courgette"]
HERBS = ["basil", "mint", "parsley"]
TEXT = [f"water the {w} plants at the roots" for w in FRUITING]
TEXT += [f"pick the ripe {w} fruit" for w in FRUITING]
TEXT += [f"the {w} flowers need bees" for w in FRUITING]
TEXT += [f"chop the fresh {w} leaves" for w in HERBS]
TEXT += [f"dry the {w} leaves in the shade" for w in HERBS]
TEXT += [f"pinch the {w} tips" for w in HERBS]
TEXT += ["slice the tomato for a salad", "roast the pepper whole", "grate the courgette raw"]
TEXT += ["tear the basil over pasta", "brew the mint as tea", "sprinkle the parsley on soup"]
SENTENCES = [s.split() for s in TEXT]
WORDS = sorted({w for s in SENTENCES for w in s})
WINDOW, NEGATIVES, ETA = 2, 3, 0.05
SNAPSHOTS = (0, 20, 90, 150, 300)  # passes over the text


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def train(seed, passes):
    rng = random.Random(seed)
    vec = {w: [rng.uniform(-1, 1), rng.uniform(-1, 1)] for w in WORDS}  # what is drawn
    ctx = {w: [rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1)] for w in WORDS}  # a word as a neighbour
    shots = {0: {w: v[:] for w, v in vec.items()}}
    for n in range(1, passes + 1):
        for s in SENTENCES:
            for i, w in enumerate(s):
                for j in range(max(0, i - WINDOW), min(len(s), i + WINDOW + 1)):
                    if j == i:
                        continue
                    # The real neighbour should score 1, a few words at random 0.
                    pairs = [(s[j], 1)] + [(rng.choice(WORDS), 0) for _ in range(NEGATIVES)]
                    pull = [0.0, 0.0]
                    for c, label in pairs:
                        gap = sigmoid(vec[w][0] * ctx[c][0] + vec[w][1] * ctx[c][1]) - label
                        for k in range(2):
                            pull[k] += gap * ctx[c][k]
                            ctx[c][k] -= ETA * gap * vec[w][k]
                    for k in range(2):
                        vec[w][k] -= ETA * pull[k]
        if n in SNAPSHOTS:
            shots[n] = {w: v[:] for w, v in vec.items()}
    return shots


def cosine(a, b):
    return (a[0] * b[0] + a[1] * b[1]) / (math.hypot(*a) * math.hypot(*b))


def apart(vec):
    """The least cosine inside a group, and the largest across the two groups."""
    within = [cosine(vec[a], vec[b]) for g in (FRUITING, HERBS) for a in g for b in g if a < b]
    across = [cosine(vec[a], vec[b]) for a in FRUITING for b in HERBS]
    return min(within), max(across)


shots = train(0, SNAPSHOTS[-1])
within, across = apart(shots[SNAPSHOTS[-1]])
assert within > 0.9 and across < 0.2
start_within, start_across = apart(shots[0])
assert start_within < start_across  # at first, mixed up
# Not one seed's luck: the groups come apart from every start tried.
for seed in range(1, 8):
    w, a = apart(train(seed, SNAPSHOTS[-1])[SNAPSHOTS[-1]])
    assert w > 0.9 and a < 0.3, seed

DRAWN = FRUITING + HERBS
xs = [shot[w][0] for shot in shots.values() for w in DRAWN]
ys = [shot[w][1] for shot in shots.values() for w in DRAWN]
ACROSS = ("1st number", math.floor(min(xs)), math.ceil(max(xs)))
UP = ("2nd number", math.floor(min(ys)), math.ceil(max(ys)))


def picture(n, labels=()):
    vec = shots[n]
    return plot(
        ACROSS,
        UP,
        points=[point(*vec[w], "fruiting crops" if w in FRUITING else "herbs", label=w if w in labels else None) for w in DRAWN],
        groups=("fruiting crops", "herbs"),
        equal=True,
    )


def least_across(vec):
    return min(cosine(vec[a], vec[b]) for a in FRUITING for b in HERBS)


def down(value):
    return f"{math.floor(value * 100) / 100:.2f}".replace("-", "−")


def up(value):
    return f"{math.ceil(value * 100) / 100:.2f}".replace("-", "−")


early = least_across(shots[20])
middle = apart(shots[90])[1]
assert early > 0.95 and 0.5 < middle < 0.8 and within >= 0.99

step("Six words of Leafline's text start at random points (seed 0). Their neighbours differ: ripe, fruit; fresh, leaves.", picture(0))
step(f"After 20 passes all six have moved one way, as each is next to the: every circle and square, cosine {down(early)} or more.", picture(20))
step(f"After 90, the circles, next to ripe and fruit, part from the squares, next to fresh and leaves: cosine across {up(middle)} at most.", picture(90))
step("After 150 passes, the two groups point two ways.", picture(150))
step(
    f"After 300: cosine {down(within)} or more inside a group, {up(across)} at most across. No one said which words are alike.",
    picture(300, ("courgette", "parsley")),
)
