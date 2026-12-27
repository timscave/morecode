"""A decision tree grown from 40 Potlark subscribers, and a new subscriber who walks down it by
answering one question at a time."""

import random

from visuals import Node, step, tree

WEEKS, SHARE = range(9), [30, 20, 14, 10, 8, 6, 5, 4, 3]  # an assumed spread of weeks since the last box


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


rng, rows = random.Random(172), []
while len(rows) < 40:
    row = subscriber(rng)
    if all(row[0] != other[0] for other in rows):  # no two in one place
        rows.append(row)
X, Y = [x for x, _ in rows], [y for _, y in rows]
assert sum(Y) == 15  # a sample picked for the lesson: 15 of 40 cancelled, not 1 in 10


def gini(cancels, n):
    return 2 * (cancels / n) * (1 - cancels / n)


def best_split(idx):
    """The cut of one column that leaves the lowest mean Gini over the two sides: (score, column,
    the largest value on the left, the cut halfway to the next value)."""
    best = None
    for column in (0, 1):
        order = sorted(idx, key=lambda i: X[i][column])
        left_cancels = 0
        for k, i in enumerate(order[:-1]):
            left_cancels += Y[i]
            a, b = X[i][column], X[order[k + 1]][column]
            if a != b:
                n, nl = len(idx), k + 1
                right_cancels = sum(Y[j] for j in idx) - left_cancels
                score = (nl * gini(left_cancels, nl) + (n - nl) * gini(right_cancels, n - nl)) / n
                if best is None or score < best[0] - 1e-12:
                    best = (score, column, a, (a + b) / 2)
    return best


def grow(idx, depth):
    """A tree `depth` questions deep, as nodes: a question, or a leaf with the cancels in it."""
    cancels = sum(Y[i] for i in idx)
    if depth == 0 or cancels in (0, len(idx)):
        leaf = Node("cancels" if 2 * cancels > len(idx) else "stays")
        leaf.cancels, leaf.size = cancels, len(idx)
        return leaf
    _, column, a, cut = best_split(idx)
    node = Node(f"weeks≤{a}" if column == 0 else f"stars≤{a}")
    node.column, node.cut = column, cut
    node.left = grow([i for i in idx if X[i][column] < cut], depth - 1)
    node.right = grow([i for i in idx if X[i][column] >= cut], depth - 1)
    return node


t = tree(grow(range(40), 3))
root = t.root
labels = {(node, child): "yes" if child is node.left else "no" for node in t if node.left for child in (node.left, node.right)}
counts = {node: f"{node.cancels}/{node.size}" for node in t if not node.left}

# A new subscriber, not one of the 40: 1 week since the last box, 2.0 stars on average.
WALK = (1, 2.0)
assert WALK not in X
path = [root]
while path[-1].left:
    node = path[-1]
    path.append(node.left if WALK[node.column] < node.cut else node.right)
assert [node.val for node in path] == ["weeks≤2", "stars≤2.1", "stars≤1.5", "cancels"]
leaf = path[-1]
assert (leaf.cancels, leaf.size) == (5, 9)


def picture(k):
    """The first k nodes of the path are passed, the next is the one asked now."""
    return t.draw(done=path[:k], now=path[k], labels=labels | (counts if k == len(path) - 1 else {}))


step("Potlark's cancel tree, grown from 40 subscribers. A new subscriber: 1 week away, 2.0 stars on average.", t.draw(labels=labels))
step("Question 1: weeks since the last box, 2 or fewer? 1 is: yes, go left.", picture(0))
step("Question 2: average stars, 2.1 or fewer? 2.0 is: yes.", picture(1))
step("Question 3: stars, 1.5 or fewer? 2.0 is not: no, go right.", picture(2))
step("A leaf: 5 of the 9 training subscribers who got here cancelled. The answer for the new one is cancels.", picture(3))
