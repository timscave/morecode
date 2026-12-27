"""A forest grows its trees side by side, each on its own draw, and averages them. Boosting grows them
one after the other, each fitted to what the ones before still get wrong, and adds them up."""

import random

from visuals import column, records, still

RATE, DEPTH = 0.5, 3
WEEKS, SHARE = range(9), [30, 20, 14, 10, 8, 6, 5, 4, 3]  # an assumed spread of weeks since the last box


def subscriber(rng):
    """One made-up subscriber: weeks away, average stars, late boxes, and the boxes (0 to 4) taken in
    the next four weeks. The rule is assumed: fewer boxes after a long time away, more with high stars."""
    away, stars = rng.choices(WEEKS, SHARE)[0], round(rng.uniform(1, 5), 1)
    late = min(rng.randint(0, 3), rng.randint(0, 3))
    mean = max(0.2, min(3.9, 3.7 - 0.35 * away + 0.3 * (stars - 3) - 0.25 * late))
    return (away, stars, late), min(4, max(0, round(rng.gauss(mean, 0.9))))


def draw(seed, n):
    rng = random.Random(seed)
    rows = [subscriber(rng) for _ in range(n)]
    return [x for x, _ in rows], [y for _, y in rows]


def small_tree(X, gaps, idx, depth, leaf=3):
    """A tree fitted to the gaps: a leaf is the mean of its gaps, a question (column, cut, yes, no),
    the cut with the lowest sum of squared errors; no leaf holds fewer than `leaf` subscribers."""
    total, n = sum(gaps[i] for i in idx), len(idx)
    if depth == 0 or n < 2 * leaf:
        return total / n
    best = None
    for c in range(3):
        order = sorted(idx, key=lambda i: X[i][c])
        left = 0.0
        for k, i in enumerate(order[:-1]):
            left += gaps[i]
            a, b = X[i][c], X[order[k + 1]][c]
            if a != b and k + 1 >= leaf and n - k - 1 >= leaf:
                score = left**2 / (k + 1) + (total - left) ** 2 / (n - k - 1)  # the larger the lower the error
                if best is None or score > best[0] + 1e-12:
                    best = (score, c, (a + b) / 2)
    if best is None:
        return total / n
    _, c, cut = best
    yes, no = [i for i in idx if X[i][c] < cut], [i for i in idx if X[i][c] >= cut]
    return (c, cut, small_tree(X, gaps, yes, depth - 1, leaf), small_tree(X, gaps, no, depth - 1, leaf))


def predict(tree, x):
    while isinstance(tree, tuple):
        tree = tree[2] if x[tree[0]] < tree[1] else tree[3]
    return tree


X, Y = draw(1, 150)  # 150 subscribers, as in the picture of the learning rate
mean = sum(Y) / 150
SUBSCRIBER = (6, 2.0, 1)  # 6 weeks away, 2.0 stars, 1 late box
rule = 3.7 - 0.35 * 6 + 0.3 * (2.0 - 3) - 0.25 * 1
assert round(rule, 2) == 1.05  # the made-up rule's mean for this subscriber, boxes in the next four weeks

# A forest: each tree on its own draw of the 150, fitted to the boxes themselves.
rng = random.Random(4)
trees = []
for _ in range(100):
    rows = [rng.randrange(150) for _ in range(150)]
    trees.append(small_tree(X, Y, rows, DEPTH))
alone = [predict(t, SUBSCRIBER) for t in trees]
forest = sum(alone) / 100

# Boosting: each tree fitted to the gaps left by the guess so far, a part (RATE) of it added.
guess, adds, boosted = [mean] * 150, [], []
for _ in range(3):
    tree = small_tree(X, [y - g for y, g in zip(Y, guess)], list(range(150)), DEPTH)
    guess = [g + RATE * predict(tree, x) for g, x in zip(guess, X)]
    adds.append(RATE * predict(tree, SUBSCRIBER))
total = mean + sum(adds)
assert round(mean, 2) == 2.53 and [round(v, 2) for v in alone[:3]] == [1.16, 1.11, 1.34] and round(forest, 2) == 1.31
assert [f"{v:.2f}" for v in adds] == ["-0.49", "-0.49", "-0.38"] and f"{total:.2f}" == "1.17"
assert round(2.53 - 0.49 - 0.49 - 0.38, 2) == 1.17  # the printed numbers add up


# One subscriber says little: 30 other training sets of 150. How far each answer is from the rule's mean, 1.05
# (three rounds of boosting, as in the picture, and a forest of 100 trees).
def both(seed):
    X2, Y2 = draw(seed, 150)
    rng2, found = random.Random(seed + 7), []
    for _ in range(100):
        found.append(predict(small_tree(X2, Y2, [rng2.randrange(150) for _ in range(150)], DEPTH), SUBSCRIBER))
    guess2, now = [sum(Y2) / 150] * 150, sum(Y2) / 150
    for _ in range(3):
        tree2 = small_tree(X2, [y - g for y, g in zip(Y2, guess2)], list(range(150)), DEPTH)
        guess2 = [g + RATE * predict(tree2, x) for g, x in zip(guess2, X2)]
        now += RATE * predict(tree2, SUBSCRIBER)
    return sum(found) / 100, now


others = [both(seed) for seed in range(1000, 1030)]
gap_forest = sum(abs(f - rule) for f, _ in others) / 30
gap_boost = sum(abs(b - rule) for _, b in others) / 30
assert (round(gap_forest, 2), round(gap_boost, 2)) == (0.27, 0.40)  # boosting, stopped at 3 rounds, is further off
assert sum(abs(b - rule) > abs(f - rule) for f, b in others) == 22  # in 22 of the 30


def signed(v):
    return f"{v:+.2f}".replace("-", "−")


still(
    "Subscriber 6 weeks away, 2.0 stars, 1 late box: boxes expected in four weeks. A forest averages; boosting adds.",
    column(
        records(["forest", "says"], [["tree 1", f"{alone[0]:.2f}"], ["tree 2", f"{alone[1]:.2f}"], ["tree 3", f"{alone[2]:.2f}"], ["mean of 100", f"{forest:.2f}"]], focus="says", now=3),
        title="side by side",
    ),
    column(
        records(
            ["boosting", "adds"],
            [["start, mean", f"{mean:.2f}"]] + [[f"tree {k + 1} × 0.5", signed(a)] for k, a in enumerate(adds)] + [["sum", f"{total:.2f}"]],
            focus="adds",
            now=4,
        ),
        title="one after the other",
    ),
)
