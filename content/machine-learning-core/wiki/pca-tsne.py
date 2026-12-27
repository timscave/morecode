"""t-SNE, run from scratch on 60 subscribers with 50 columns, twice with other starting points, beside the first
two directions of PCA. The groups' sizes and the distances between them change from one run to the other."""

import math
import random

from visuals import column, plot, point, still

GROUPS = ("veggie fans", "quick cooks", "family cooks")
TASTES = [2.4, 2.0, 1.7, 1.4, 1.1]


def subscribers(seed):
    """60 made-up subscribers in 3 groups of 20, with 50 columns of dish counts from 5 tastes (as pca-variance):
    each group has a middle taste profile and its own spread of taste (assumed)."""
    load_rng = random.Random(5)
    load = [[(1 + 0.3 * load_rng.gauss(0, 1)) if d // 10 == t else 0.25 * load_rng.gauss(0, 1) for d in range(50)] for t in range(5)]
    rng = random.Random(seed)
    kinds = [((2.0, 0, 0, 0, 0), 0.35), ((0.5, 1.5, 0, 0, 0), 1.1), ((-1.0, 0, 1.8, 0, 0), 0.7)]
    rows, kind = [], []
    for g, (middle, wide) in enumerate(kinds):
        for _ in range(20):
            taste = [m + wide * rng.gauss(0, 1) for m in middle]
            rows.append([max(0, round(5 + sum(TASTES[t] * taste[t] * load[t][d] for t in range(5)) + rng.gauss(0, 1))) for d in range(50)])
            kind.append(g)
    mean = [sum(c) / 60 for c in zip(*rows)]
    spread = [math.sqrt(sum((v - m) ** 2 for v in c) / 60) for c, m in zip(zip(*rows), mean)]
    return [[(v - m) / s for v, m, s in zip(r, mean, spread)] for r in rows], kind


def affinities(rows, perplexity):
    """How near each pair is, as a chance: for each subscriber a Gaussian over the others, whose width is found
    so that its perplexity is the one asked for; then the two directions averaged."""
    n = len(rows)
    far = [[sum((a - b) ** 2 for a, b in zip(rows[i], rows[j])) for j in range(n)] for i in range(n)]
    p = []
    for i in range(n):
        low, high, beta = 0.0, None, 1.0
        for _ in range(60):
            w = [0.0 if j == i else math.exp(-beta * far[i][j]) for j in range(n)]
            total = sum(w)
            entropy = math.log(total) + beta * sum(far[i][j] * w[j] for j in range(n)) / total
            if abs(entropy - math.log(perplexity)) < 1e-6:
                break
            if entropy > math.log(perplexity):
                low, beta = beta, beta * 2 if high is None else (beta + high) / 2
            else:
                high, beta = beta, (beta + low) / 2
        p.append([x / total for x in w])
    return [[(p[i][j] + p[j][i]) / (2 * n) for j in range(n)] for i in range(n)]


def pull(p, y, exaggerate=1.0):
    """The gradient of the Kullback–Leibler divergence of the map's chances from the columns' chances, with
    respect to each map point. The map's chance of a pair falls with their distance as 1 / (1 + distance²)."""
    n = len(y)
    xs, ys = [r[0] for r in y], [r[1] for r in y]
    near = [[0.0] * n for _ in range(n)]
    total = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            near[i][j] = near[j][i] = 1 / (1 + (xs[i] - xs[j]) ** 2 + (ys[i] - ys[j]) ** 2)
            total += 2 * near[i][j]
    grad = [[0.0, 0.0] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            m = 4 * (exaggerate * p[i][j] - near[i][j] / total) * near[i][j]
            grad[i][0] += m * (xs[i] - xs[j])
            grad[i][1] += m * (ys[i] - ys[j])
            grad[j][0] -= m * (xs[i] - xs[j])
            grad[j][1] -= m * (ys[i] - ys[j])
    return grad


def divergence(p, y):
    """The Kullback–Leibler divergence itself."""
    n = len(y)
    near = [[1 / (1 + math.dist(y[i], y[j]) ** 2) for j in range(n)] for i in range(n)]
    total = sum(near[i][j] for i in range(n) for j in range(n) if i != j)
    return sum(p[i][j] * math.log(p[i][j] / (near[i][j] / total)) for i in range(n) for j in range(n) if i != j)


def start(seed, n):
    rng = random.Random(seed)
    return [[rng.gauss(0, 0.01), rng.gauss(0, 0.01)] for _ in range(n)]


def tsne(p, seed, steps=300):
    """Gradient descent with momentum and a gain for each number (it grows while the gradient keeps its sign),
    from a start at random near 0. For the first 100 steps the chances are multiplied by 12 (early exaggeration).
    Learning rate 100."""
    y = start(seed, len(p))
    speed = [[0.0, 0.0] for _ in p]
    gain = [[1.0, 1.0] for _ in p]
    for step in range(steps):
        grad = pull(p, y, 12.0 if step < 100 else 1.0)
        for i in range(len(y)):
            for c in (0, 1):
                same = (grad[i][c] > 0) == (speed[i][c] > 0)
                gain[i][c] = max(0.01, gain[i][c] * 0.8 if same else gain[i][c] + 0.2)
                speed[i][c] = (0.5 if step < 100 else 0.8) * speed[i][c] - 100 * gain[i][c] * grad[i][c]
                y[i][c] += speed[i][c]
    return y


def first_two(rows):
    """The first two directions of PCA: repeated multiplication with the covariances, the first then taken out."""
    n = len(rows)
    cov = [[sum(r[a] * r[b] for r in rows) / n for b in range(50)] for a in range(50)]
    found = []
    for k in range(2):
        v = [1.0 + 0.01 * ((a * 7 + k * 3) % 11) for a in range(50)]
        for _ in range(500):
            w = [sum(cov[a][b] * v[b] for b in range(50)) for a in range(50)]
            norm = math.sqrt(sum(x * x for x in w))
            w = [x / norm for x in w]
            done = max(abs(p - q) for p, q in zip(v, w)) < 1e-12
            v = w
            if done:
                break
        spread = sum(v[a] * sum(cov[a][b] * v[b] for b in range(50)) for a in range(50))
        found.append(v)
        cov = [[cov[a][b] - spread * v[a] * v[b] for b in range(50)] for a in range(50)]
    return [[sum(a * b for a, b in zip(r, v)) for v in found] for r in rows]


def sizes(points, kind):
    """The spread of each group (the root of the mean squared distance from its middle) and the distances between middles."""
    middles, spreads = [], []
    for g in range(3):
        mine = [p for p, k in zip(points, kind) if k == g]
        middle = [sum(c) / len(mine) for c in zip(*mine)]
        middles.append(middle)
        spreads.append(math.sqrt(sum(sum((a - b) ** 2 for a, b in zip(p, middle)) for p in mine) / len(mine)))
    return spreads, [math.dist(middles[a], middles[b]) for a, b in ((0, 1), (0, 2), (1, 2))]


rows, kind = subscribers(3)
chances = affinities(rows, 15)
columns_sizes = sizes(rows, kind)
SEEDS = (11, 7)
maps = [tsne(chances, seed) for seed in SEEDS]
pca_map = first_two(rows)
# Each map ended where its descent stopped, and the divergence fell from where it began.
for y, seed in zip(maps, SEEDS):
    assert divergence(chances, y) < divergence(chances, start(seed, 60)) and max(abs(g) for row in pull(chances, y) for g in row) < 0.001
assert [round(divergence(chances, y), 2) for y in maps] == [0.37, 0.62]


def ratios(points):
    """The spreads of the groups as multiples of the first group's, and the gaps between their middles as multiples of the smallest."""
    spreads, gaps = sizes(points, kind)
    return [round(v / spreads[0], 1) for v in spreads], [round(v / min(gaps), 1) for v in gaps]


assert ratios(rows) == ([1.0, 1.6, 1.3], [1.1, 1.3, 1.0])  # in the 50 columns: spreads of A, B, C; gaps A-B, A-C, B-C
assert ratios(pca_map) == ([1.0, 2.4, 1.4], [1.1, 1.3, 1.0])
assert ratios(maps[0]) == ([1.0, 1.4, 1.1], [1.3, 1.9, 1.0]) and ratios(maps[1]) == ([1.0, 3.1, 1.3], [1.0, 1.3, 1.0])


def panel(points, across, up, title):
    most = 10 * math.ceil(max(abs(v) for p in points for v in p) / 10) if title != "First two directions" else math.ceil(max(abs(v) for p in points for v in p))
    spreads, gaps = ratios(points)
    note = f"Widths {spreads[0]:g} : {spreads[1]:g} : {spreads[2]:g}. Gaps {gaps[0]:g} : {gaps[1]:g} : {gaps[2]:g}."
    dots = [point(x, y, GROUPS[k]) for (x, y), k in zip(points, kind)]
    return column(plot((across, -most, most), (up, -most, most), points=dots, groups=GROUPS, equal=True), title=title, note=note)


still(
    "60 subscribers in 3 groups, 50 columns. Widths: veggie, quick, family; gaps: veggie–quick, veggie–family, quick–family. In the columns the quick cooks are 1.6 times as wide as the veggie fans, on one t-SNE map 1.4 and on another 3.1.",
    panel(pca_map, "direction 1", "direction 2", "First two directions"),
    panel(maps[0], "map 1", "map 2", "t-SNE, one start"),
    panel(maps[1], "map 1", "map 2", "t-SNE, another start"),
)
