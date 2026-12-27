"""Change 4 of the 40 subscribers and the tree changes: here even its first question. A tree is
unstable: small changes in its data move its cuts."""

import random

from visuals import Node, column, still, tree

WEEKS, SHARE = range(9), [30, 20, 14, 10, 8, 6, 5, 4, 3]  # an assumed spread of weeks since the last box
GROUPS = ("cancelled", "stayed")
AXES = ("weeks since last box", 0, 8), ("average stars", 1, 5)


def subscriber(rng):
    """One made-up subscriber: (weeks since the last box, average stars) and 1 if they cancelled.
    The rule is assumed: a long time away, or low stars a few weeks away, make a cancel likely."""
    away, stars = rng.choices(WEEKS, SHARE)[0], round(rng.uniform(1, 5), 1)
    late, weeks = min(rng.randint(0, 3), rng.randint(0, 3)), rng.randint(1, 150)
    rng.choice([3, 5])
    if away >= 5:
        p = 0.85 if stars < 3.5 else 0.45
    elif away >= 3:
        p = 0.7 if stars < 3 else 0.1
    else:
        p = 0.45 if stars < 2 else 0.04
    p += 0.15 * (late >= 2) + 0.1 * (6 < weeks <= 12)
    return (away, stars), int(rng.random() < p)




def forty(seed):
    rng, rows = random.Random(seed), []
    while len(rows) < 40:
        row = subscriber(rng)
        if all(row[0] != other[0] for other in rows):  # no two in one place
            rows.append(row)
    return [x for x, _ in rows], [y for _, y in rows]


def pool(seed, n):
    """n subscribers in n different places, as the 40 are."""
    rng, rows = random.Random(seed), []
    while len(rows) < n:
        row = subscriber(rng)
        if all(row[0] != other[0] for other in rows):
            rows.append(row)
    return rows


def gini(cancels, n):
    return 2 * (cancels / n) * (1 - cancels / n)


def grow(rows, depth):
    """A tree `depth` questions deep, as nodes: a question, or a leaf with its cancels."""
    cancels = sum(y for _, y in rows)
    if depth == 0 or cancels in (0, len(rows)):
        leaf = Node("cancels" if 2 * cancels > len(rows) else "stays")
        leaf.cancels, leaf.size = cancels, len(rows)
        return leaf
    best = None
    for column_ in (0, 1):
        order = sorted(rows, key=lambda r: r[0][column_])
        left_cancels = 0
        for k, (spot, y) in enumerate(order[:-1]):
            left_cancels += y
            a, b = spot[column_], order[k + 1][0][column_]
            if a != b:
                nl = k + 1
                score = (nl * gini(left_cancels, nl) + (len(rows) - nl) * gini(cancels - left_cancels, len(rows) - nl)) / len(rows)
                if best is None or score < best[0] - 1e-12:
                    best = (score, column_, a, (a + b) / 2)
    _, c, a, cut = best
    node = Node(f"weeks≤{a}" if c == 0 else f"stars≤{a}")
    node.column, node.cut = c, cut
    node.left = grow([r for r in rows if r[0][c] < cut], depth - 1)
    node.right = grow([r for r in rows if r[0][c] >= cut], depth - 1)
    return node


def questions(node):
    return [] if not node.left else [node.val] + questions(node.left) + questions(node.right)


def says(node, spot):
    """What a tree answers for a subscriber at `spot`: 1 for cancels."""
    while node.left:
        node = node.left if spot[node.column] < node.cut else node.right
    return int(node.val == "cancels")


def drawn(rows):
    t = tree(grow(rows, 2))
    labels = {(n, c): "yes" if c is n.left else "no" for n in t if n.left for c in (n.left, n.right)}
    labels |= {n: f"{n.cancels} of {n.size}" for n in t if not n.left}
    return t.draw(labels=labels), questions(t.root)


rows = pool(172, 40)
assert sum(y for _, y in rows) == 15  # a sample picked for the lesson: 15 of 40 cancelled, not 1 in 10
spare = pool(9000, 150)
first, questions_first = drawn(rows)
original = grow(rows, 2)
rng_new = random.Random(4242)
others = [subscriber(rng_new)[0] for _ in range(2000)]  # 2,000 other subscribers, drawn as in `tree-grown`
before = [says(original, spot) for spot in others]
assert questions_first == ["weeks≤2", "stars≤2.1"]

# Swap 4 of the 40 for 4 others, 1,000 times. The one shown is the first whose first question changes.
rng, changed_first, changed_any, shown, differ = random.Random(5), 0, 0, None, []
for trial in range(1000):
    swapped = list(rows)
    for i, new in zip(rng.sample(range(40), 4), rng.sample(spare, 4)):
        swapped[i] = new
    picture, asked = drawn(swapped)
    after = grow(swapped, 2)
    differ.append(sum(says(after, spot) != b for spot, b in zip(others, before)) / 2000)
    changed_first += asked[0] != questions_first[0]
    changed_any += asked != questions_first
    if shown is None and asked[0] != questions_first[0]:
        shown = (picture, asked)
assert (changed_first, changed_any) == (82, 684) and shown[1] == ["weeks≤4", "stars≤2.2"], (changed_first, changed_any, shown[1])

# A changed cut may change no answer: how much the answers move, on the 2,000 others.
assert round(100 * sum(differ) / 1000, 1) == 6.3 and sum(d > 0 for d in differ) == 475, (sum(differ) / 1000, sum(d > 0 for d in differ))
still(
    "Two trees of two questions each: the 40 subscribers, and the same with 4 of them swapped for 4 others.",
    column(first, title="the 40 subscribers"),
    column(shown[0], title="4 swapped"),
)
