"""A model version: what it is made of, and how it did on the newest weeks whose claims are final. v6 is the
rental check of weeks 1 to 8. v7 is fitted on weeks 23 to 28 and compared with v6 on weeks 29 and 30, which
neither has seen; each has a limit that declines 1 request in 26 of the latest requests, set without a label.
The world is the one of the monitoring lesson: from week 15 renters follow a new relation more and more."""

import math
import random

from visuals import column, records, still

# Assumed, and a sample: 4,000 rentals a week of which about 1 in 20 go bad (Borrowbench's rate is 1 in 1,000).
N, START, SPAN = 4000, 14, 16
LN70, LN300 = math.log(70), math.log(300)
A_OLD, A_NEW = -4.1, -3.9068463630974293


def week(rng, relation):
    rows = []
    for _ in range(N):
        u0, e, ug, z1, z2, uy = rng.random(), rng.expovariate(1 / 1.8), rng.random(), rng.gauss(0, 1), rng.gauss(0, 1), rng.random()
        late = 0.0 if u0 < 0.4 else min(12.0, e)
        value = math.exp(LN300 + 0.3 * z2) if ug < 0.10 else math.exp(LN70 + 0.55 * z1)
        old = 1 / (1 + math.exp(-(A_OLD + 0.55 * late + 0.12 * value / 100)))
        new = 1 / (1 + math.exp(-(A_NEW + 0.20 * late + 0.55 * value / 100)))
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



rng = random.Random(15)
weeks = [week(rng, min(1.0, max(0.0, (t - START) / SPAN))) for t in range(1, 35)]


def version(first, last, latest):
    """Fit on weeks first to last; the limit declines 1 in 26 of the requests of the two weeks `latest`."""
    w = fit([r for wk in weeks[first - 1 : last] for r in wk])
    rows = [r for t in latest for r in weeks[t - 1]]
    return w, sorted((risk(w, r) for r in rows), reverse=True)[len(rows) // 26 - 1]


def caught(v, rows):
    w, limit = v
    declined = [r for r in rows if risk(w, r) >= limit]
    return sum(r[2] for r in declined) / sum(r[2] for r in rows), len(declined) / len(rows)


v6, v7 = version(1, 8, (9, 10)), version(23, 28, (33, 34))
newest = weeks[28] + weeks[29]  # weeks 29 and 30: the newest whose claims are final at the end of week 34
(c6, d6), (c7, d7) = caught(v6, newest), caught(v7, newest)
# Over 20 samples (seeds 0 to 19) v7 caught more than v6 each time: 11 (8 to 15) of 100 against 15.5 (12 to 21).
assert (round(100 * c6), round(100 * c7)) == (11, 16) and 0.077 <= c6 <= 0.149 and 0.119 <= c7 <= 0.208, (c6, c7)
assert abs(d6 - 1 / 26) < 0.01 and abs(d7 - 1 / 26) < 0.01


def minus(x):
    return f"{x:.1f}".replace("-", "−")


still(
    "v6 and v7 of the check, scored on weeks 29 and 30, which neither has seen; all claims are in.",
    column(
        records(
            ["made of", "v6", "v7"],
            [
                ["code", "a41f9c2", "e03b7d1"],
                ["data", "weeks 1–8", "weeks 23–28"],
                ["settings", "2 features", "2 features"],
                ["limit", minus(v6[1]), minus(v7[1])],
                ["caught", f"{100 * c6:.0f} of 100", f"{100 * c7:.0f} of 100"],
                ["approver", "claims lead", "claims lead"],
            ],
            focus="v7",
            now=[1, 4],
        ),
        title="Two versions",
    ),
    column(
        records(
            ["to keep", "so that"],
            [["model file", "it can run"], ["feature code", "same inputs"], ["its limit", "same declines"], ["weeks learned", "refit, compare"]],
        ),
        title="Kept with each",
    ),
)
