"""Three things that can change under the rental check, each alone and in full for 4 weeks: the inputs
(more garden tools), how common the bad answer is (more tools kept), and the relation between the two
(thieves with a clean history). The same small check, fitted on weeks 1 to 8 and with its limit set on
weeks 9 and 10, is scored on each."""

import math
import random

from visuals import column, records, still

# Assumed, and a sample: 4,000 rentals a week of which about 1 in 20 go bad (Borrowbench's rate is 1 in 1,000).
N = 4000
LN70, LN300 = math.log(70), math.log(300)
A_OLD, A_NEW = -4.1, -3.9068463630974293  # the intercepts: the bad rate is 5.1% under either relation
VALUE_BINS = [0, 50, 100, 150, 200, 250, 300, 350, 400, 1e9]  # euros
LATE_BINS = [-1, 0, 1, 2, 3, 4, 6, 1e9]  # days


def week(rng, relation=0.0, garden=0.10, shift=0.0):
    """4,000 rentals: (days late, tool value in euros, bad)."""
    rows = []
    for _ in range(N):
        u0, e, ug, z1, z2, uy = rng.random(), rng.expovariate(1 / 1.8), rng.random(), rng.gauss(0, 1), rng.gauss(0, 1), rng.random()
        late = 0.0 if u0 < 0.4 else min(12.0, e)
        value = math.exp(LN300 + 0.3 * z2) if ug < garden else math.exp(LN70 + 0.55 * z1)
        old = 1 / (1 + math.exp(-(A_OLD + shift + 0.55 * late + 0.12 * value / 100)))
        new = 1 / (1 + math.exp(-(A_NEW + shift + 0.20 * late + 0.55 * value / 100)))
        rows.append((late, value, uy < (1 - relation) * old + relation * new))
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


def histogram(rows, column, edges):
    counts = [0] * (len(edges) - 1)
    for r in rows:
        counts[next(i for i in range(len(counts)) if r[column] <= edges[i + 1])] += 1
    return counts


def psi(last, now):
    """The population stability index of two histograms: the sum of (share now − share before) × ln(now / before)."""
    n, m = sum(last), sum(now)
    return sum((b / m - a / n) * math.log((b / m) / (a / n)) for a, b in zip(last, now))


rng = random.Random(1)
weeks = [week(rng) for _ in range(10)]
before = [r for wk in weeks[:8] for r in wk]
w = fit(before)
limit = sorted((risk(w, r) for r in weeks[8] + weeks[9]), reverse=True)[2 * N // 26 - 1]
last_value, last_late = histogram(before, 1, VALUE_BINS), histogram(before, 0, LATE_BINS)

CASES = [  # what changed, in full, for 4 weeks
    ("no change", {}),
    ("inputs", {"garden": 0.30}),  # spring: 3 requests in 10 for a garden tool, not 1 in 10
    ("the label", {"shift": 0.4}),  # more tools kept: the odds of a bad rental ×1.5
    ("the relation", {"relation": 1.0}),  # clean histories, dear tools
]
found = []
for name, change in CASES:
    rows = [r for _ in range(4) for r in week(rng, **change)]
    declined = [r for r in rows if risk(w, r) >= limit]
    bad = sum(r[2] for r in rows)
    said = sum(1 / (1 + math.exp(-risk(w, r))) for r in rows) / len(rows)
    found.append((
        max(psi(last_value, histogram(rows, 1, VALUE_BINS)), psi(last_late, histogram(rows, 0, LATE_BINS))),
        len(declined) / len(rows), sum(r[2] for r in declined) / bad, said, bad / len(rows),
    ))

# Over 40 samples (seeds 0 to 39, as here), the medians of PSI, declined, caught, said and bad:
# no change 0.001, 3.8%, 31%, 5.2%, 5.2%; inputs 0.22, 4.1%, 32%, 5.5%, 5.5%;
# the label 0.001, 3.8%, 28%, 5.2%, 7.1%; the relation 0.001, 3.8%, 11%, 5.2%, 5.1%.
MIDDLE = [(0.001, 0.038, 0.31, 0.052, 0.052), (0.22, 0.041, 0.32, 0.055, 0.055), (0.001, 0.038, 0.275, 0.052, 0.071), (0.001, 0.038, 0.106, 0.052, 0.051)]
for got, usual in zip(found, MIDDLE):
    assert abs(got[0] - usual[0]) < 0.03 and all(abs(a - b) < 0.02 for a, b in zip(got[1:], usual[1:])), (got, usual)

assert found[1][0] > 0.1 > max(found[0][0], found[2][0], found[3][0])  # only the inputs move the histograms
assert abs(found[1][2] - found[0][2]) < 0.03  # the inputs moved and the share caught did not
assert found[2][2] < found[0][2] - 0.01 and found[2][4] > found[0][3] + 0.01  # the label: more bad, the check says the same
assert found[3][2] < found[0][2] / 2  # the relation: a third as many caught, and the inputs look the same


def pct(x, digits=1):
    return f"{100 * x:.{digits}f}%"


NAMES = ["none", "inputs", "label", "relation"]
still(
    "Each change alone, 4 weeks of 4,000 rentals, against the check and limit of weeks 1 to 10.",
    column(
        records(
            ["change", "what"],
            [["none", "as before"], ["inputs", "more mowers"], ["label", "more kept"], ["relation", "looks clean"]],
        ),
        title="First: what changed",
    ),
    column(
        records(
            ["change", "PSI", "caught"],
            [[name, f"{f[0]:.2f}", pct(f[2], 0)] for name, f in zip(NAMES, found)],
            focus="caught",
            now=3,
        ),
        title="Second: what the check did",
        note="PSI of the feature that moved most",
    ),
)
