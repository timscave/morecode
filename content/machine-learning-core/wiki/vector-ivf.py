"""IVF: k-means cuts 40 made-up job notes into 3 lists, and a question is compared with the centers
first, then with the notes of the nearest lists only."""

import math
import random

from visuals import line, plot, point, side, step

rng = random.Random(4)
NOTES = [(round(rng.uniform(0.5, 9.5), 1), round(rng.uniform(0.5, 9.5), 1)) for _ in range(40)]
NAMES = ("list A", "list B", "list C")
QUESTION = (4.4, 4.4)  # a question near a border


def k_means(points, k, rounds=20):
    centers = rng.sample(points, k)
    for _ in range(rounds):
        lists = [min(range(k), key=lambda c: math.dist(p, centers[c])) for p in points]
        centers = [tuple(sum(p[d] for p, g in zip(points, lists) if g == c) / lists.count(c) for d in (0, 1)) for c in range(k)]
    return centers, lists


CENTERS, LISTS = k_means(NOTES, 3)
CENTERS = sorted(CENTERS)  # A on the left
LISTS = [min(range(3), key=lambda c: math.dist(p, CENTERS[c])) for p in NOTES]


def search(q, probes):
    """IVF: the distance to every center, then to every note of the `probes` nearest lists."""
    order = sorted(range(3), key=lambda c: math.dist(q, CENTERS[c]))[:probes]
    inside = [i for i, g in enumerate(LISTS) if g in order]
    best = min(inside, key=lambda i: math.dist(q, NOTES[i]))
    return order, best, 3 + len(inside)


exact = min(range(40), key=lambda i: math.dist(QUESTION, NOTES[i]))
one, one_best, one_cost = search(QUESTION, 1)
two, two_best, two_cost = search(QUESTION, 2)
assert [LISTS.count(c) for c in range(3)] == [13, 17, 10]
assert (one, one_cost, two, two_cost) == ([0], 16, [0, 1], 33) and two_best == exact != one_best
far, near = math.dist(QUESTION, NOTES[one_best]), math.dist(QUESTION, NOTES[exact])
assert (round(far, 1), round(near, 1), LISTS[exact]) == (1.5, 0.7, 1)

# Over 1,000 questions at random places (seed 1): how often each finds the true nearest note.
places = random.Random(1)
questions = [(places.uniform(0, 10), places.uniform(0, 10)) for _ in range(1000)]
rate = {p: sum(search(q, p)[1] == min(range(40), key=lambda i: math.dist(q, NOTES[i])) for q in questions) / 1000 for p in (1, 2)}
assert rate == {1: 0.931, 2: 1.0}


def to_centers():
    return [line([QUESTION, c], dashed=True) for c in CENTERS]


def cell(c, group=None):
    """Where center c is the nearest: the side of each border it is on."""
    sides = []
    for o in range(3):
        if o != c:
            (x1, y1), (x2, y2) = CENTERS[c], CENTERS[o]
            sides.append((x1 - x2, y1 - y2, (x2 * x2 + y2 * y2 - x1 * x1 - y1 * y1) / 2))
    return side(*sides, group=group)


def picture(probed=(), lines=(), question=True, done=None, bad=None):
    dots = [point(*spot, NAMES[g], mark="done" if i == done else ("bad" if i == bad else None)) for i, (spot, g) in enumerate(zip(NOTES, LISTS))]
    dots += [point(*c, NAMES[k], big=True) for k, c in enumerate(CENTERS)]
    if question:
        dots.append(point(*QUESTION, label="question", mark="now"))
    return plot(("1st number", 0, 10), ("2nd number", 0, 10), points=dots, lines=list(lines), areas=[cell(c) for c in probed], groups=NAMES, equal=True)


step("k-means cuts 40 job notes into 3 lists: 13, 17 and 10 notes, each with its center (large).", picture(question=False))
step("A question near a border is compared with the 3 centers first: list A's is nearest.", picture(lines=to_centers()))
step(f"With 1 probe, only list A is searched: 3 + 13 = 16 distances. Its nearest note is {far:.1f} away.", picture(probed=[0], bad=one_best))
step(f"The true nearest is in list B, {near:.1f} away. 2 probes find it: 3 + 13 + 17 = 33 distances of 40.", picture(probed=[0, 1], done=exact))
