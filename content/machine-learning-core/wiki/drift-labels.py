"""Claims come up to 28 days after a return, so the newest weeks cannot be scored yet. The same drift as in
drift-late-answers, looked at on the evening of week 24: final claims reach week 20, the claims of the
first week after a return (4 in 10 of the bad rentals, assumed) reach week 23, and nothing is known yet of week 24."""

import math
import random

from visuals import line, plot, point, step, box

# Assumed, and a sample: 4,000 rentals a week of which about 1 in 20 go bad (Borrowbench's rate is 1 in 1,000).
N, START, SPAN = 4000, 14, 16
LN70, LN300 = math.log(70), math.log(300)
A_OLD, A_NEW = -4.1, -3.9068463630974293
EARLY = 0.4  # the share of the bad rentals claimed in the first week after the return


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


TODAY = 24
rng, claims = random.Random(2), random.Random(2 + 9999)
weeks = [week(rng, min(1.0, max(0.0, (t - START) / SPAN))) for t in range(1, TODAY + 1)]
w = fit([r for wk in weeks[:8] for r in wk])
limit = sorted((risk(w, r) for r in weeks[8] + weeks[9]), reverse=True)[2 * N // 26 - 1]

final, first = {}, {}  # (bad rentals declined, bad rentals) for the weeks whose claims are known
for t in range(11, TODAY + 1):
    bad = [r for r in weeks[t - 1] if r[2]]
    early = [r for r in bad if claims.random() < EARLY]
    final[t] = (sum(risk(w, r) >= limit for r in bad), len(bad))
    first[t] = (sum(risk(w, r) >= limit for r in early), len(early))
FINAL_TO, FIRST_TO = TODAY - 4, TODAY - 1  # final claims to week 20, first-week claims to week 23
pct = lambda pair: 100 * pair[0] / pair[1]  # noqa: E731

# The floor: weeks 11 to 14 caught p0 of the bad rentals; two weeks pooled stay above p0 − 3 standard errors, 99.9 times in 100.
p0 = sum(final[t][0] for t in range(11, 15)) / sum(final[t][1] for t in range(11, 15))
bad_two = sum(final[t][1] for t in (19, 20))
floor = p0 - 3 * math.sqrt(p0 * (1 - p0) / bad_two)
caught_two = sum(final[t][0] for t in (19, 20)) / bad_two
assert round(100 * p0) == 31 and round(100 * floor, 1) == 24.2 and round(100 * caught_two, 1) == 23.7, (p0, floor, caught_two)
assert caught_two < floor  # the claims of weeks 19 and 20 say it: today
# Here every request's outcome is drawn as known. In real life a declined one has none, and 1 in 10 of them approved at random
# stand for the rest, 10 times each: the share caught is D ÷ (A + D) with D worked out from the explored ones.
caught_bad = round(caught_two * bad_two)  # declined and bad
approved_bad = bad_two - caught_bad
se_explored = 100 * approved_bad * math.sqrt(10 * caught_bad) / bad_two**2  # in points: the standard deviation of D is √(10 D)
se_known = 100 * math.sqrt(p0 * (1 - p0) / bad_two)
assert round(se_known, 1) == 2.2 and round(se_explored, 1) == 5.6, (se_known, se_explored)
first_two = sum(first[t][0] for t in (22, 23)) / sum(first[t][1] for t in (22, 23))
assert first_two < p0 - 3 * math.sqrt(p0 * (1 - p0) / sum(first[t][1] for t in (22, 23)))  # and so do those of 22 and 23

# What needs no label: the shares of requests the check declines, and PSI against weeks 1 to 8, did not move.
declined = [100 * sum(risk(w, r) >= limit for r in weeks[t - 1]) / N for t in range(11, TODAY + 1)]
assert max(declined) < 4.6 and min(declined) > 3.1, (min(declined), max(declined))


def histogram(rows, column, edges):
    counts = [0] * (len(edges) - 1)
    for r in rows:
        counts[next(i for i in range(len(counts)) if r[column] <= edges[i + 1])] += 1
    return counts


def psi(last, now):
    """Half a rental in every bin, so that an empty one can be worked out."""
    n, m = sum(last) + 0.5 * len(last), sum(now) + 0.5 * len(now)
    return sum(((b + 0.5) / m - (a + 0.5) / n) * math.log(((b + 0.5) / m) / ((a + 0.5) / n)) for a, b in zip(last, now))


VALUE_BINS, LATE_BINS = [0, 50, 100, 150, 200, 250, 300, 350, 400, 1e9], [-1, 0, 1, 2, 3, 4, 6, 1e9]
LEVELS = (0.0064, 0.0047)  # the largest but one of 300 weeks with nothing changed, for a week against 8 weeks of 4,000 rentals
before = [r for wk in weeks[:8] for r in wk]
for t in range(11, TODAY + 1):
    assert psi(histogram(before, 1, VALUE_BINS), histogram(weeks[t - 1], 1, VALUE_BINS)) < LEVELS[0]
    assert psi(histogram(before, 0, LATE_BINS), histogram(weeks[t - 1], 0, LATE_BINS)) < LEVELS[1]
# Over 40 samples, an alarm on the pooled claims of the last 2 weeks is known in week 24 for first-week claims and 25 for
# final claims (middle half 23 to 26 for both); an alarm on PSI fires in 12 of 40, and in 10 of 30 with no change at all.

SHOWN = TODAY


def picture(final_to, first_to=None, level=False):
    points = [point(t, pct(final[t]), "final claims") for t in range(11, final_to + 1)]
    points += [point(t, pct(first[t]), "first week") for t in range(FINAL_TO + 1, (first_to or FINAL_TO) + 1)]
    lines = [line([(t, pct(final[t])) for t in range(11, final_to + 1)], mark="now")]
    if level:
        lines.append(line([(10, 100 * floor), (25, 100 * floor)], name="floor", dashed=True))
    return plot(
        ("week of the return", 10, 25),
        ("caught of 100 bad", 0, 50),
        points=points,
        lines=lines,
        areas=[box(left=FINAL_TO + 0.5, group=None)],
        groups=("final claims", "first week"),
    )


step("Evening of week 24: claims run 28 days from the return, so final ones reach week 20.", picture(FINAL_TO))
step("First-week claims reach weeks 21 to 23: 4 in 10 of the bad rentals, so each is noisier.", picture(FINAL_TO, FIRST_TO))
step("Floor 24.2, from weeks 11 to 14. Weeks 19 and 20 together caught 23.7: the alarm is today.", picture(FINAL_TO, FIRST_TO, level=True))
