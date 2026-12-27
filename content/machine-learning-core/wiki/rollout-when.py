"""When to train again: never, by the calendar, on a signal, or every week. The world of the monitoring lesson (from week
15 more and more renters follow a new relation), 40 weeks, 30 samples. A new model is fitted on the 8 newest weeks whose
claims are final (those up to 4 weeks old are not), and its limit declines the 1 request in 26 of the latest 2 weeks.
The results of the 30 samples are kept below; one sample is run again here and must lie inside them."""

import math
import random

from visuals import column, records, still

# Assumed, and a sample: 4,000 rentals a week of which about 1 in 20 go bad (Borrowbench's rate is 1 in 1,000).
N, START, SPAN, WEEKS = 4000, 14, 16, 40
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




def cut_of(w, rows):
    return sorted((risk(w, r) for r in rows), reverse=True)[len(rows) // 26 - 1]


def run(seed, retrain_at=(18, 26, 34)):
    """One sample of 40 weeks, with the check never trained again and with it trained at the end of the weeks given: for
    each, the share of the bad rentals of each week 11 to 40 that it declines."""
    rng = random.Random(seed)
    weeks = [week(rng, min(1.0, max(0.0, (t - START) / SPAN))) for t in range(1, WEEKS + 1)]
    first = fit([r for wk in weeks[:8] for r in wk])
    w, limit = first, cut_of(first, weeks[8] + weeks[9])
    old, old_limit = w, limit
    never, again = {}, {}
    for t in range(11, WEEKS + 1):
        bad = sum(r[2] for r in weeks[t - 1])
        never[t] = sum(r[2] and risk(old, r) >= old_limit for r in weeks[t - 1]) / bad
        again[t] = sum(r[2] and risk(w, r) >= limit for r in weeks[t - 1]) / bad
        if t in retrain_at:
            w = fit([r for wk in weeks[t - 12 : t - 4] for r in wk])  # weeks t − 11 to t − 4
            limit = cut_of(w, weeks[t - 2] + weeks[t - 1])
    return never, again


# Over 30 samples (seeds 0 to 29), the middle one and the range of: caught in weeks 15 to 40 and in weeks 31 to 40.
WHEN = [  # (when, trainings, weeks 15 to 40, weeks 31 to 40), in whole units of 1 in 100
    ("never", 0, (16.5, 14.8, 18.5), (10.7, 9.2, 12.9)),
    ("8 weeks", 3, (18.6, 17.1, 20.2), (14.8, 13.5, 16.9)),
    ("claims fall", 5, (19.0, 17.8, 20.2), (15.8, 14.4, 17.2)),
    ("every week", 29, (19.3, 18.5, 20.1), (16.5, 14.9, 17.9)),
]
BEST = 18.1  # a check fitted and scored on weeks that all follow the new relation: 12 samples, 16.3 to 20.0

never, every8 = run(4)
mean = lambda c, a, b: 100 * sum(c[t] for t in range(a, b + 1)) / (b - a + 1)  # noqa: E731
for caught, (_, _, late, last) in ((never, WHEN[0]), (every8, WHEN[1])):
    assert late[1] <= mean(caught, 15, 40) <= late[2] and last[1] <= mean(caught, 31, 40) <= last[2], (mean(caught, 15, 40), mean(caught, 31, 40))
assert mean(every8, 31, 40) > mean(never, 31, 40) and BEST > WHEN[3][3][0]
assert [w[1] for w in WHEN] == [0, 3, 5, 29] and len(range(12, 41)) == 29  # one for each week from 12 to 40


still(
    "40 weeks, 30 samples. Caught of 100 bad: the middle one, in weeks 15 to 40 and 31 to 40.",
    column(
        records(
            ["retrain", "runs", "15–40", "31–40"],
            [[name, str(n), f"{a[0]:.1f}", f"{b[0]:.1f}"] for name, n, a, b in WHEN] + [["best", "", "", f"{BEST:.1f}"]],
            focus="31–40",
            now=3,
        ),
        title="What it caught",
    ),
    column(
        records(
            ["retrain", "fits when"],
            [["on a date", "change is slow"], ["on a signal", "change is sudden"], ["every week", "labels come fast"]],
        ),
        title="Fits",
    ),
)
