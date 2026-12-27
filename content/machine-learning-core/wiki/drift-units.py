"""An upstream job starts to write a renter's average days late in hours: 24 times as large. PSI says
"drift", but it is a bug: every value that is not 0 moves by one factor, and the new values are not
possible. Set beside it, a spring week, where the tool values really changed."""

import math
import random

from visuals import column, records, still

# Assumed, and a sample: 4,000 rentals a week of which about 1 in 20 go bad (Borrowbench's rate is 1 in 1,000).
N = 4000
LN70, LN300 = math.log(70), math.log(300)
A_OLD = -4.1
LATE_BINS = [-1, 0, 1, 2, 3, 4, 6, 1e9]
VALUE_BINS = [0, 50, 100, 150, 200, 250, 300, 350, 400, 1e9]


def week(rng, garden=0.10, hours=False):
    rows = []
    for _ in range(N):
        u0, e, ug, z1, z2, uy = rng.random(), rng.expovariate(1 / 1.8), rng.random(), rng.gauss(0, 1), rng.gauss(0, 1), rng.random()
        late = 0.0 if u0 < 0.4 else min(12.0, e)
        value = math.exp(LN300 + 0.3 * z2) if ug < garden else math.exp(LN70 + 0.55 * z1)
        bad = uy < 1 / (1 + math.exp(-(A_OLD + 0.55 * late + 0.12 * value / 100)))
        rows.append((late * 24 if hours else late, value, bad))  # the label does not depend on the unit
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


def shares(rows, column, edges):
    counts = [0] * (len(edges) - 1)
    for r in rows:
        counts[next(i for i in range(len(counts)) if r[column] <= edges[i + 1])] += 1
    return [(c + 0.5) / (len(rows) + 0.5 * len(counts)) for c in counts]


def psi(last, now, column, edges):
    return sum((b - a) * math.log(b / a) for a, b in zip(shares(last, column, edges), shares(now, column, edges)))


def deciles(rows, column):
    v = sorted(r[column] for r in rows)
    return [v[len(v) * k // 10] for k in range(1, 10)]  # the 10th to the 90th percentile


rng = random.Random(1)  # the draws of drift-kinds: weeks 1 to 10, then a week with nothing changed (not used), then spring
weeks = [week(rng) for _ in range(10)]
before = [r for wk in weeks[:8] for r in wk]
w = fit(before)
limit = sorted((risk(w, r) for r in weeks[8] + weeks[9]), reverse=True)[2 * N // 26 - 1]
for _ in range(4):
    week(rng)
spring = [r for _ in range(4) for r in week(rng, garden=0.30)]
hours = [r for _ in range(4) for r in week(rng, hours=True)]


def declined(rows):
    return sum(risk(w, r) >= limit for r in rows) / len(rows)


month = before  # weeks 1 to 8
found = {
    "spring": (psi(month, spring, 1, VALUE_BINS), declined(spring), [b / a for a, b in zip(deciles(month, 1), deciles(spring, 1))]),
    "hours": (psi(month, hours, 0, LATE_BINS), declined(hours), [b / a for a, b in zip(deciles(month, 0), deciles(hours, 0)) if a > 0]),
}
# print({k: (round(v[0], 3), round(v[1], 3), [round(r, 2) for r in v[2]]) for k, v in found.items()})
assert all(22.5 < r < 24.5 for r in found["hours"][2]) and len(found["hours"][2]) == 5  # every decile above 0: about ×24
assert 1.0 < min(found["spring"][2]) and max(found["spring"][2]) < 2.1  # a drift moves the deciles by 1.1 to 2.0, not by one factor
assert found["hours"][0] > 1 and found["hours"][1] > 0.5 and found["spring"][1] < 0.05

# Four renters' averages, last month and this week, from the same job.
RENTERS = [("Ana", 0.0), ("Ben", 0.5), ("Cem", 1.0), ("Dia", 3.0)]
rows = [[name, f"{d:g}", f"{d * 24:g}", "24" if d else "0"] for name, d in RENTERS]


def pct(x):
    return f"{100 * x:.1f}%"


still(
    "Four renters' average days late, once the job wrote hours; spring's tool values for contrast.",
    column(
        records(["renter", "month", "week", "×"], rows, focus="week", now=[1, 2, 3]),
        title="Days late, as written",
        note="every one above 0 is 24 times as large",
    ),
    column(
        records(
            ["change", "PSI", "declined", "deciles ×"],
            [[name, f"{psi_:.2f}", pct(dec), f"{min(r):.1f}–{max(r):.1f}"] for name, (psi_, dec, r) in found.items()],
            focus="declined",
            now=1,
        ),
        title="Two weeks, both over 0.1",
        note="4 weeks of 4,000 rentals against weeks 1 to 8",
    ),
)
