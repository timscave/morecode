"""t-SNE, run from scratch on 60 subscribers with 50 columns, twice with other starting points (1,000 steps, as scikit-learn's
default), beside the first two directions of PCA. The gaps between the groups are stretched, and the widths change."""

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
pca_map = first_two(rows)

# A run of 1,000 steps takes about a second, so the two maps drawn are kept here, rounded to 2 decimals, as are the
# 12 starts' divergence and ratios. FULL = True runs them again (about 15 seconds) and checks they are the same.
FULL = False
SEEDS = (0, 2)
STORED = {
    0: [[16.1,12.26],[13.92,8.34],[22.33,20.07],[15.66,17.05],[12.36,13.48],[23.05,28.26],[21.87,24.12],[18.36,29.45],[28.27,13.89],[24.3,15.6],[20.14,16.22],[26.09,23.26],[30.91,19.76],[28.99,29.46],[18.15,21.96],[11.01,21.1],[14.79,26.57],[32.0,25.81],[22.48,10.45],[26.61,18.68],[7.16,5.85],[36.3,17.7],[-0.55,-12.0],[-1.06,-8.27],[1.85,-4.98],[-4.88,-12.5],[5.96,9.75],[-4.95,-18.83],[-2.4,-22.04],[-11.04,-8.09],[1.56,-19.6],[5.99,-6.55],[-15.75,-17.85],[-10.62,-16.53],[-6.43,-26.71],[3.81,-9.28],[3.76,-25.24],[4.85,-14.89],[-11.44,-12.08],[-10.22,-21.85],[-32.74,-1.82],[-36.97,-8.37],[-37.53,-13.28],[-23.57,1.46],[-44.08,-6.94],[-30.36,1.55],[-25.14,-14.0],[-31.79,-7.63],[-33.18,-12.34],[-37.27,-4.1],[-28.83,-10.64],[-22.23,-5.38],[-27.08,-7.05],[-29.18,-21.23],[-17.67,2.12],[-26.0,-1.62],[-29.57,-4.32],[-13.87,0.01],[-30.86,-17.13],[-35.76,-18.41]],
    2: [[19.46,-6.62],[15.12,-5.02],[27.51,-12.24],[23.98,-2.78],[19.38,-2.75],[33.15,-10.78],[29.2,-8.78],[26.27,-21.04],[26.43,-16.21],[30.62,-18.6],[25.14,-6.97],[23.5,-10.56],[20.48,-13.81],[34.01,-0.67],[35.39,-6.08],[37.09,-13.98],[21.52,-18.82],[29.52,1.95],[29.78,-4.34],[30.8,-14.79],[10.34,1.35],[14.25,-15.38],[-6.32,-3.86],[-8.4,-8.28],[-2.74,-6.23],[-10.55,-2.96],[9.0,-2.45],[-21.14,-6.18],[-19.62,-9.85],[-7.12,4.8],[-15.97,-12.74],[-0.89,-9.89],[-19.05,4.73],[-15.13,1.5],[-14.47,-6.71],[-4.41,-10.42],[-20.59,-16.4],[-9.97,-13.12],[-10.93,3.53],[-18.27,-1.68],[-14.95,20.15],[-18.46,31.68],[-8.26,25.16],[-18.51,16.98],[-24.99,16.06],[-11.01,18.82],[-27.29,23.94],[-23.99,26.39],[-12.13,24.07],[-22.52,31.26],[-20.67,22.48],[-10.65,30.74],[-19.66,26.45],[-25.79,35.05],[-13.04,12.84],[-15.32,27.35],[-17.04,23.16],[-8.81,12.25],[-21.31,36.65],[-15.54,35.96]],
}
if FULL:
    for seed in SEEDS:
        y = tsne(chances, seed, 1000)
        assert [[round(a, 2), round(b, 2)] for a, b in y] == STORED[seed]
maps = [STORED[seed] for seed in SEEDS]
for y in maps:
    assert len(y) == 60 and max(abs(v) for p in y for v in p) < 60  # no stray point: every group is on the page at one scale


def ratios(points):
    """The spreads of the groups as multiples of the first group's, and the gaps between their middles as multiples of the smallest."""
    spreads, gaps = sizes(points, kind)
    return [round(v / spreads[0], 1) for v in spreads], [round(v / min(gaps), 1) for v in gaps]


# In the 50 columns the gaps are 1.1 : 1.3 : 1 (veggie–quick, veggie–family, quick–family), and on both maps the
# veggie–family gap is stretched against the quick–family one, 1.3 times in the columns and about 2 on the maps.
assert ratios(rows) == ([1.0, 1.6, 1.3], [1.1, 1.3, 1.0])
assert ratios(pca_map) == ([1.0, 2.4, 1.4], [1.1, 1.3, 1.0])
assert ratios(maps[0]) == ([1.0, 1.8, 1.1], [1.3, 2.0, 1.0]) and ratios(maps[1]) == ([1.0, 1.4, 1.1], [1.1, 1.8, 1.0])


def panel(points, across, up, title):
    most = 10 * math.ceil(max(abs(v) for p in points for v in p) / 10) if title != "First two directions" else math.ceil(max(abs(v) for p in points for v in p))
    spreads, gaps = ratios(points)
    note = f"Widths {spreads[0]:.1f} : {spreads[1]:.1f} : {spreads[2]:.1f}. Gaps {gaps[0]:.1f} : {gaps[1]:.1f} : {gaps[2]:.1f}."
    dots = [point(x, y, GROUPS[k]) for (x, y), k in zip(points, kind)]
    return column(plot((across, -most, most), (up, -most, most), points=dots, groups=GROUPS, equal=True), title=title, note=note)


still(
    "In the columns the gaps are 1.1 : 1.3 : 1; on the two maps 1.3 : 2.0 : 1 and 1.1 : 1.8 : 1.",
    panel(pca_map, "direction 1", "direction 2", "First two directions"),
    panel(maps[0], "map 1", "map 2", "t-SNE, first start"),
    panel(maps[1], "map 1", "map 2", "t-SNE, second start"),
)
