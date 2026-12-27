"""A new subscriber asks its 5 nearest neighbors: the distance is measured on columns scaled with the
training rows' mean and spread, and the majority of the 5 answers."""

import math
import random

from visuals import level, line, plot, point, step

GROUPS = ("cancelled", "stayed")
AXES = ("weeks away, scaled", -1.5, 4), ("stars, scaled", -2, 2.5)
NEW = (6, 3.5)  # the new subscriber: 6 weeks since the last box, 3.5 stars on average


def subscriber(rng):
    """One made-up subscriber: (weeks away, average stars), and 1 if they cancelled. The rule is assumed:
    the longer away and the lower the stars, the more cancel (about 1 in 3 here, not Potlark's 1 in 10)."""
    away, stars = rng.choices(range(9), [30, 20, 14, 10, 8, 6, 5, 4, 3])[0], round(rng.uniform(1, 5), 2)
    late, weeks = min(rng.randint(0, 3), rng.randint(0, 3)), rng.randint(1, 150)
    if away >= 5:
        p = 0.85 if stars < 3.5 else 0.45
    elif away >= 3:
        p = 0.7 if stars < 3 else 0.1
    else:
        p = 0.45 if stars < 2 else 0.04
    p += 0.15 * (late >= 2) + 0.1 * (6 < weeks <= 12)
    return (away, stars), int(rng.random() < p)


rng = random.Random(35)
rows = [subscriber(rng) for _ in range(48)]
raw, cancelled = [x for x, _ in rows], [y for _, y in rows]
assert len(set(raw)) == 48 and sum(cancelled) == 17  # no two equal rows

# Scale each column with the mean and the spread of the 48 training rows, and the new subscriber with the same two.
mean = [sum(c) / 48 for c in zip(*raw)]
spread = [math.sqrt(sum((v - m) ** 2 for v in c) / 48) for c, m in zip(zip(*raw), mean)]
assert [round(m, 2) for m in mean] == [1.83, 2.76] and [round(s, 2) for s in spread] == [1.85, 1.01]


def scaled(x):
    return tuple((v - m) / s for v, m, s in zip(x, mean, spread))


train, new = [scaled(x) for x in raw], scaled(NEW)
order = sorted(range(48), key=lambda i: math.dist(new, train[i]))
near, far = order[:5], order[5]
d = [math.dist(new, train[i]) for i in order[:6]]
assert [round(v, 2) for v in d] == [0.74, 1.08, 1.23, 1.26, 1.31, 1.47]
votes = sum(cancelled[i] for i in near)
assert votes == 4  # 4 of the 5 cancelled, so the majority says cancels, with 4/5 = 0.8 as a rough chance
# Without scaling, a week counts as much as a star, and the nearest 5 are not the same.
by_raw = sorted(range(48), key=lambda i: math.dist(NEW, raw[i]))[:5]
assert len(set(by_raw) & set(near)) == 3

ring = level(lambda x, y: math.dist((x, y), new), d[4] + 0.005, new)


def draw(shown=(), marked=(), lines=(), ring_line=None, answer=None):
    dots = [
        point(x, y, GROUPS[0] if c else GROUPS[1], label=f"{d[shown.index(i)]:.2f}" if i in shown and shown.index(i) not in (2, 3) else None, mark="now" if i in marked else None)
        for i, ((x, y), c) in enumerate(zip(train, cancelled))
    ]
    me = point(*new, label="new", mark=answer)
    return plot(*AXES, points=dots + [me], lines=[*lines, *([ring_line] if ring_line else [])], groups=GROUPS, equal=True)


def to(i):
    return line([new, train[i]], dashed=True)


step("48 Potlark subscribers with their columns scaled: the circles cancelled (17), the squares stayed (31). The new grey dot is 6 weeks away with 3.5 stars. Will they cancel?", draw())
step("Its distance to a subscriber is the straight line between the dots. The 5 nearest are 0.74, 1.08, 1.23, 1.26 and 1.31 away; the next one is 1.47.", draw(near, lines=[to(i) for i in near]))
step("The ring is the 5th distance, 1.31. Inside it are the 5 nearest: 4 circles, who cancelled, and 1 square, who stayed.", draw(marked=near, ring_line=ring))
step("The majority says cancels. 4 of 5 is a rough chance of 0.8, and a thin one: it comes from 5 subscribers.", draw(marked=near, ring_line=ring, answer="done"))
