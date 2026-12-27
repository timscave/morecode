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


# Over 30 samples (seeds 0 to 29), in the same worlds: the share of the bad rentals caught, in points of 100, as the mean of weeks 31 to 40
# and of weeks 15 to 40, and the trainings of each way; the signal is the first-week claims of the latest 2 weeks since the last training under
# 22 in 100 (assumed), at least 4 weeks after it. Seed 4 is run again below, for never and every 8 weeks.
SAMPLES = {
    "never": ([10.79, 10.93, 12.06, 10.18, 10.80, 9.17, 11.53, 10.27, 10.71, 9.18, 10.05, 10.70, 9.50, 11.53, 9.86, 11.81, 10.08, 10.14, 11.00, 11.16, 11.36, 10.83, 10.27, 10.47, 9.85, 10.67, 10.08, 11.95, 10.98, 12.94],
        [17.03, 16.56, 17.52, 16.23, 17.14, 14.75, 17.75, 16.14, 17.60, 16.48, 16.30, 17.04, 15.60, 18.04, 16.50, 18.10, 16.16, 15.97, 16.53, 16.95, 17.84, 16.52, 16.47, 16.53, 15.66, 16.32, 15.07, 18.30, 17.24, 18.47], 0),
    "every 8 weeks": ([15.10, 15.65, 14.48, 14.21, 15.18, 14.45, 13.70, 14.79, 13.77, 13.78, 14.18, 16.22, 13.41, 14.71, 14.82, 16.08, 14.97, 14.37, 13.56, 14.97, 16.07, 14.80, 14.61, 13.28, 13.54, 14.11, 14.81, 13.79, 14.19, 16.71],
        [18.98, 18.59, 18.07, 18.17, 19.15, 17.46, 18.66, 18.34, 18.74, 18.62, 18.02, 19.25, 17.46, 19.33, 18.91, 19.75, 18.63, 18.28, 17.73, 18.53, 19.70, 18.17, 18.55, 17.84, 18.09, 17.05, 17.69, 18.90, 18.39, 20.06], 3),
    "on a signal": ([16.09, 16.20, 16.33, 14.74, 16.27, 16.81, 14.15, 16.15, 15.59, 14.29, 14.72, 16.29, 15.19, 16.05, 15.33, 17.05, 16.80, 14.54, 15.81, 15.89, 16.38, 15.27, 16.54, 13.80, 14.69, 14.35, 15.52, 14.70, 14.52, 17.23],
        [19.62, 19.02, 19.20, 18.42, 19.80, 18.32, 18.74, 18.61, 19.73, 18.90, 18.40, 19.42, 18.08, 20.09, 19.19, 19.80, 19.30, 17.90, 18.83, 18.88, 19.96, 18.49, 19.25, 18.19, 18.12, 18.20, 17.75, 19.48, 18.86, 20.29], 5),
    "every week": ([16.43, 16.39, 16.74, 15.56, 16.21, 17.54, 15.82, 16.85, 16.79, 15.18, 15.63, 16.53, 15.81, 16.25, 15.53, 17.90, 17.19, 15.81, 16.27, 16.43, 16.78, 15.86, 16.82, 14.69, 15.03, 15.28, 16.27, 15.96, 15.19, 17.52],
        [19.92, 19.20, 19.32, 18.77, 19.86, 19.08, 19.24, 19.38, 19.83, 19.37, 19.03, 19.46, 18.68, 19.90, 19.74, 20.10, 19.66, 18.80, 19.27, 19.11, 19.69, 18.78, 19.80, 18.85, 18.86, 18.44, 18.85, 19.71, 18.98, 20.03], 29),
}
BEST = 18.1  # a check fitted and scored on weeks that all follow the new relation: 12 samples, 16.3 to 20.0

median = lambda xs: sorted(xs)[len(xs) // 2 - 1] / 2 + sorted(xs)[len(xs) // 2] / 2  # noqa: E731
WHEN = {name: (median(last), median(late), n) for name, (last, late, n) in SAMPLES.items()}
assert [round(v[0], 1) for v in WHEN.values()] == [10.7, 14.5, 15.7, 16.3] and [round(v[1], 1) for v in WHEN.values()] == [16.5, 18.5, 18.9, 19.3]
assert [v[2] for v in WHEN.values()] == [0, 3, 5, 29] and len(range(12, 41)) == 29  # one training for each week from 12 to 40


def paired(better, worse):
    """The gap in points of 100, in each sample (weeks 31 to 40): how many samples the first wins, and the middle gap."""
    gaps = [a - b for a, b in zip(SAMPLES[better][0], SAMPLES[worse][0])]
    return sum(g > 0 for g in gaps), median(gaps)


PAIRS = [("every 8 weeks", "never"), ("on a signal", "every 8 weeks"), ("every week", "every 8 weeks"), ("every week", "on a signal")]
GAPS = [paired(*pair) for pair in PAIRS]
assert [(w, round(g, 1)) for w, g in GAPS] == [(30, 4.1), (30, 0.8), (30, 1.5), (29, 0.6)], GAPS
assert paired("on a signal", "never")[0] == 30 and round(paired("on a signal", "never")[1], 1) == 4.9 and round(paired("every week", "never")[1], 1) == 5.4 and paired("every week", "never")[0] == 30  # 5 trainings win 4.9 points over never, 29 win 5.4
assert BEST > WHEN["every week"][0]

never, every8 = run(4)
mean = lambda c, a, b: 100 * sum(c[t] for t in range(a, b + 1)) / (b - a + 1)  # noqa: E731
for caught, name in ((never, "never"), (every8, "every 8 weeks")):
    assert abs(mean(caught, 31, 40) - SAMPLES[name][0][4]) < 0.01 and abs(mean(caught, 15, 40) - SAMPLES[name][1][4]) < 0.01


SHORT = {"never": "never", "every 8 weeks": "8 weeks", "on a signal": "signal", "every week": "every week"}
still(
    "40 weeks, 30 samples. Caught of 100 bad rentals: the middle sample, and gaps in the same samples.",
    column(
        records(
            ["retrain", "runs", "15–40", "31–40"],
            [[SHORT[name], str(n), f"{late:.1f}", f"{last:.1f}"] for name, (last, late, n) in WHEN.items()] + [["best", "", "", f"{BEST:.1f}"]],
            focus="31–40",
            now=3,
        ),
        title="First: what it caught",
    ),
    column(
        records(
            ["weeks 31–40", "gap", "wins"],
            [[f"{SHORT[a].replace('every week', 'weekly')} − {SHORT[b].replace('every week', 'weekly')}", f"{g:.1f}", f"{w}/30"] for (a, b), (w, g) in zip(PAIRS, GAPS)],
            focus="gap",
        ),
        title="Second: the same samples, paired",
    ),
)
