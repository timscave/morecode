"""Gradient boosting for squared error: start from one guess for everybody, then fit a small tree to the
gaps between the guess and the truth, add a part of it, and repeat. Each tree corrects the ones before."""

import random

from visuals import line, plot, point, step

RATE = 0.5  # the learning rate η
AXES = ("average stars", 1, 5), ("boxes in 4 weeks", 0, 4)


def boxes(rng, stars):
    """An assumed rule: subscribers who rate recipes higher take more of the next four weeks' boxes."""
    mean = 1.2 if stars < 2.5 else 2.6 if stars < 3.5 else 3.5
    return min(4, max(0, round(rng.gauss(mean, 0.7))))


rng, rows = random.Random(8), []
while len(rows) < 24:
    stars = round(rng.uniform(1, 5), 1)
    if all(stars != s for s, _ in rows):
        rows.append((stars, boxes(rng, stars)))
rows.sort()
X, Y = [s for s, _ in rows], [y for _, y in rows]
n = len(rows)


def small_tree(xs, gaps, depth=2):
    """A tree fitted to the gaps: a leaf is the mean of its gaps; a question is the cut that makes the
    sum of squared errors lowest. Gives (cut, yes, no), or the number of a leaf."""
    mean_ = sum(gaps) / len(gaps)
    if depth == 0 or len(set(xs)) == 1:
        return mean_
    best = None
    for k in range(1, len(xs)):
        if xs[k - 1] == xs[k]:
            continue
        left, right = gaps[:k], gaps[k:]
        ml, mr = sum(left) / len(left), sum(right) / len(right)
        sse = sum((g - ml) ** 2 for g in left) + sum((g - mr) ** 2 for g in right)
        if best is None or sse < best[0] - 1e-12:
            best = (sse, k, (xs[k - 1] + xs[k]) / 2)
    _, k, cut = best
    return (cut, small_tree(xs[:k], gaps[:k], depth - 1), small_tree(xs[k:], gaps[k:], depth - 1))


def predict(tree, x):
    while isinstance(tree, tuple):
        tree = tree[1] if x < tree[0] else tree[2]
    return tree


def mse(guess):
    return sum((y - g) ** 2 for y, g in zip(Y, guess)) / n


# Squared error ½(y − F)²: its slope in F is −(y − F), so the negative slope is the gap (the residual).
for y, f in zip(Y, [2.0] * n):
    h = 1e-6
    slope = (0.5 * (y - (f + h)) ** 2 - 0.5 * (y - (f - h)) ** 2) / (2 * h)
    assert abs(-slope - (y - f)) < 1e-6

start = sum(Y) / n
assert start == 2.5 and round(mse([start] * n), 3) == 1.833


def guess_at(trees, x):
    return start + sum(RATE * predict(t, x) for t in trees)


def cuts_of(tree):
    return [] if not isinstance(tree, tuple) else [tree[0]] + cuts_of(tree[1]) + cuts_of(tree[2])


def staircase(f, cuts):
    """A function that is constant between cuts, as a list of points with a jump at each cut."""
    edges = [1.0] + sorted(cuts) + [5.0]
    found = []
    for a, b in zip(edges, edges[1:]):
        found += [(a, f((a + b) / 2)), (b, f((a + b) / 2))]
    return found


def picture(trees, extra=None):
    """The 24 subscribers, the guess made by `trees` so far, its gaps, and optionally a second line."""
    guesses = [guess_at(trees, x) for x in X]
    cuts = [c for t in trees for c in cuts_of(t)]
    lines = [line(staircase(lambda x: guess_at(trees, x), cuts), mark="now")]
    lines += [line([(x, y), (x, g)], dashed=True) for x, y, g in zip(X, Y, guesses)]
    if extra is not None:
        tree = extra
        more = [c for t in trees + [tree] for c in cuts_of(t)]
        lines.append(line(staircase(lambda x: guess_at(trees, x) + predict(tree, x), more), dashed=True, mark="open"))
    return plot(*AXES, points=[point(x, y) for x, y in zip(X, Y)], lines=lines), mse(guesses)


trees, shown = [], []
first, error0 = picture(trees)
step(f"The first guess is the mean, 2.5 boxes, for all 24 subscribers (the solid line). Dashed: the gaps. Mean squared error **{error0:.3f}**.", first)
errors = [error0]
for k in range(3):
    gaps = [y - guess_at(trees, x) for x, y in zip(X, Y)]
    tree = small_tree(X, gaps)
    cuts = sorted(cuts_of(tree))
    both, _ = picture(trees, extra=tree)
    step(f"Tree {k + 1} is fitted to the gaps, not to the boxes: {len(cuts) + 1} leaves, with cuts at {', '.join(f'{c:.2f}' for c in cuts)}. The dashed staircase: the guess with it added.", both)
    trees.append(tree)
    now, error = picture(trees)
    errors.append(error)
    note = ""
    if k == 2:
        # One subscriber (1.8 stars, 4 boxes, the spike) is most of the last fall in the sum of squared gaps.
        before = Y[5] - guess_at(trees[:2], X[5])
        after = Y[5] - guess_at(trees, X[5])
        assert (X[5], Y[5]) == (1.8, 4)
        assert round(24 * errors[-2], 1) == 12.7 and round(24 * error, 1) == 6.9  # the sums of squared gaps
        assert round(before**2 - after**2, 1) == 3.4 and round(24 * errors[-2] - 24 * error, 1) == 5.8  # 3.4 of the fall of 5.8
        note = " More than half of this last fall is one subscriber, 1.8 stars and 4 boxes: the spike is a fit to one noisy point."
    step(f"Add half of it (η = 0.5) to the guess. Mean squared error **{error:.3f}**, from {errors[-2]:.3f}.{note}", now)
assert [round(e, 3) for e in errors] == [1.833, 0.842, 0.53, 0.289]
