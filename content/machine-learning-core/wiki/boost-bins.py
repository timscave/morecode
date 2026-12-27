"""Libraries put each column's values in bins and try cuts only between bins: a few cuts to try instead of
one between every two different values."""

import random

from visuals import line, plot, point, step

AXES = ("average stars", 1, 5), ("boxes in 4 weeks", 0, 4)
EDGES = [2, 3, 4]  # four bins of equal width, as a picture; libraries choose theirs from the values


def boxes(rng, stars):
    """The assumed rule of the boosting pictures: higher stars, more of the next four weeks' boxes."""
    mean = 1.2 if stars < 2.5 else 2.6 if stars < 3.5 else 3.5
    return min(4, max(0, round(rng.gauss(mean, 0.7))))


rng, rows = random.Random(8), []
while len(rows) < 24:
    stars = round(rng.uniform(1, 5), 1)
    if all(stars != s for s, _ in rows):
        rows.append((stars, boxes(rng, stars)))
rows.sort()
X, Y = [s for s, _ in rows], [y for _, y in rows]

between = [round((a + b) / 2, 2) for a, b in zip(X, X[1:])]  # a cut between every two different values
assert len(set(X)) == 24 and len(between) == 23
inside = [sum(lo <= x < hi for x in X) for lo, hi in zip([1] + EDGES, EDGES + [5.01])]
assert inside == [7, 5, 6, 6] and sum(inside) == 24  # the subscribers in each bin


def picture(cuts, mark=None):
    dots = [point(x, y) for x, y in zip(X, Y)]
    return plot(*AXES, points=dots, lines=[line([(c, 0), (c, 4)], dashed=mark is None, mark=mark) for c in cuts])


step("24 subscribers, each with its own average stars. A tree tries a cut between every two values: **23** cuts.", picture(between))
step("Put the values in 4 bins, here of equal width. Only **3** cuts are left to try: 7, 5, 6 and 6 subscribers are in the bins.", picture(EDGES, "now"))
