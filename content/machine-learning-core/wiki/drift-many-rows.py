"""With enough rows a test finds a difference that does not matter. The tool values of a week against last
month's, by a two-sample Kolmogorov–Smirnov test: a small shift (garden tools 12 in 100 requests, not 10)
is found in a week of 70,000 rentals and not in a week of 1,000, and in both the check declines the same
share of requests."""

import bisect
import math
import random

from visuals import column, records, still

LN70, LN300 = math.log(70), math.log(300)
A_OLD = -4.1  # as in drift-late-answers: the old relation, a sample with about 1 bad rental in 20


def requests(rng, n, garden):
    """n requests: (days late, tool value, bad)."""
    rows = []
    for _ in range(n):
        u0, e, ug, z1, z2, uy = rng.random(), rng.expovariate(1 / 1.8), rng.random(), rng.gauss(0, 1), rng.gauss(0, 1), rng.random()
        late = 0.0 if u0 < 0.4 else min(12.0, e)
        value = math.exp(LN300 + 0.3 * z2) if ug < garden else math.exp(LN70 + 0.55 * z1)
        rows.append((late, value, uy < 1 / (1 + math.exp(-(A_OLD + 0.55 * late + 0.12 * value / 100)))))
    return rows


def fit(rows):
    """Logistic regression on days late and the value in hundreds of euros, by Newton's method."""
    a = b = c = 0.0
    for _ in range(25):
        g0 = g1 = g2 = h00 = h01 = h02 = h11 = h12 = h22 = 0.0
        for late, value, y in rows:
            x = value / 100
            p = 1 / (1 + math.exp(-(a * late + b * x + c)))
            r, v = p - y, p * (1 - p)
            g0, g1, g2 = g0 + r * late, g1 + r * x, g2 + r
            h00, h01, h02, h11, h12, h22 = h00 + v * late * late, h01 + v * late * x, h02 + v * late, h11 + v * x * x, h12 + v * x, h22 + v
        m = [[h00, h01, h02, g0], [h01, h11, h12, g1], [h02, h12, h22, g2]]
        for i in range(3):
            top = max(range(i, 3), key=lambda k: abs(m[k][i]))
            m[i], m[top] = m[top], m[i]
            for k in range(3):
                if k != i:
                    f = m[k][i] / m[i][i]
                    m[k] = [u - f * t for u, t in zip(m[k], m[i])]
        da, db, dc = (m[i][3] / m[i][i] for i in range(3))
        a, b, c = a - da, b - db, c - dc
        if abs(da) + abs(db) + abs(dc) < 1e-8:
            break
    return [a, b, c]


def risk(w, r):
    return w[0] * r[0] + w[1] * r[1] / 100 + w[2]


def values(rng, n, garden):
    return [math.exp(LN300 + 0.3 * rng.gauss(0, 1)) if rng.random() < garden else math.exp(LN70 + 0.55 * rng.gauss(0, 1)) for _ in range(n)]


def ks(a, b):
    """The largest gap between the two samples' shares below any value, and the test's p-value."""
    a, b = sorted(a), sorted(b)
    d = max(abs((i + 1) / len(a) - bisect.bisect_right(b, x) / len(b)) for i, x in enumerate(a))
    d = max(d, max(abs(bisect.bisect_right(a, x) / len(a) - (j + 1) / len(b)) for j, x in enumerate(b)))
    lam = d * math.sqrt(len(a) * len(b) / (len(a) + len(b)))
    p = 2 * sum((-1) ** (k - 1) * math.exp(-2 * k * k * lam * lam) for k in range(1, 100)) if lam > 0.27 else 1.0
    return d, min(1.0, max(p, 0.0))


def psi(last, now, edges=(0, 50, 100, 150, 200, 250, 300, 350, 400, math.inf)):
    def shares(v):
        c = [0] * (len(edges) - 1)
        for x in v:
            c[next(i for i in range(len(c)) if x <= edges[i + 1])] += 1
        return [(k + 0.5) / (len(v) + 4.5) for k in c]

    return sum((b - a) * math.log(b / a) for a, b in zip(shares(last), shares(now)))


rng = random.Random(5)
# The check, as in the other pictures: fitted on 32,000 labelled requests, its limit set to decline 1 request
# in 26 of 104,000 more (no label used).
w = fit(requests(rng, 32_000, 0.10))
DRAWS = [(rng.random(), rng.random(), rng.expovariate(1 / 1.8), rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(104_000)]
# Each draw as a request with an ordinary tool and as one with a garden tool: u0 and ug decide which it is.
RISKS = []
for u0, ug, e, z1, z2 in DRAWS:
    late = 0.0 if u0 < 0.4 else min(12.0, e)
    RISKS.append((ug, risk(w, (late, math.exp(LN70 + 0.55 * z1))), risk(w, (late, math.exp(LN300 + 0.3 * z2)))))
limit = sorted((ordinary if ug >= 0.10 else garden for ug, ordinary, garden in RISKS), reverse=True)[104_000 // 26 - 1]


def declined(garden):
    """The share of requests the check declines when `garden` of them are for garden tools. The same draws for every
    share, so that only the requests that turn into garden tools differ."""
    return sum((g if ug < garden else o) >= limit for ug, o, g in RISKS) / len(RISKS)


CASES = [  # (what changed, rentals in the week, garden share of the week)
    ("12 in 100 garden", 70_000, 0.12),
    ("12 in 100 garden", 1_000, 0.12),
    ("30 in 100, spring", 1_000, 0.30),
]
before = declined(0.10)
found = []
for name, n, garden in CASES:
    month, now = values(rng, 4 * n, 0.10), values(rng, n, garden)
    d, p = ks(now, month)
    found.append((name, n, d, p, psi(month, now), declined(garden)))
assert found[0][3] < 1e-6 and found[1][3] > 0.05 and found[2][3] < 1e-6  # found, not found, found
assert found[0][4] > 0.0005 and found[0][4] < 0.01  # PSI above the level of 70,000 with nothing changed, and small
assert abs(found[0][5] - before) < 0.003  # the check's declined share moves by less than 0.3 points
assert found[2][5] > before + 0.002


def p_text(p):
    return "<0.000001" if p < 1e-6 else f"{p:.2f}"


WEEKS = ["1st", "2nd", "3rd"]
still(
    "A two-sample KS test of the tool value: a week against 4 times as many rentals last month.",
    column(
        records(
            ["week", "rentals", "garden", "p-value"],
            [[name, f"{n:,}", f"{round(100 * g)}%", p_text(p)] for name, (_, n, g), (_, _, _, p, _, _) in zip(WEEKS, CASES, found)],
            focus="p-value",
            now=0,
        ),
        title="First: is there a difference?",
    ),
    column(
        records(
            ["week", "PSI", "declined"],
            [[name, f"{f[4]:.3f}", f"{100 * before:.2f}→{100 * f[5]:.2f}%"] for name, f in zip(WEEKS, found)],
            focus="declined",
            now=0,
        ),
        title="Second: does it matter?",
        note="PSI of that week; declined: of 100 requests",
    ),
)
