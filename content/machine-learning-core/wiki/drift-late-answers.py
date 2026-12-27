"""The rental check answers every request in time, and its catches slowly fall. A small check is fitted on
weeks 1 to 8, its limit set on weeks 9 and 10 (it declines the 1 request in 26 it likes least, no label
used), and then scored week by week on rentals whose claims are final. From week 15 more and more
renters follow a new relation: a clean history is no longer a sign of safety."""

import math
import random

from visuals import line, plot, point, step

# Assumed, and a sample: 4,000 rentals a week of which about 1 in 20 go bad (Borrowbench's rate is 1 in 1,000).
N, START, SPAN = 4000, 14, 16
LN70, LN300 = math.log(70), math.log(300)
A_OLD, A_NEW = -4.1, -3.9068463630974293  # the intercepts: the bad rate is 5.1% before and after


def week(rng, relation=0.0):
    """4,000 rentals: (days late, tool value in euros, bad). `relation` is the share that follows the new one."""
    rows = []
    for _ in range(N):
        u0, e, ug, z1, z2, uy = rng.random(), rng.expovariate(1 / 1.8), rng.random(), rng.gauss(0, 1), rng.gauss(0, 1), rng.random()
        late = 0.0 if u0 < 0.4 else min(12.0, e)
        value = math.exp(LN300 + 0.3 * z2) if ug < 0.10 else math.exp(LN70 + 0.55 * z1)  # 1 in 10 asks for a garden tool
        old = 1 / (1 + math.exp(-(A_OLD + 0.55 * late + 0.12 * value / 100)))
        new = 1 / (1 + math.exp(-(A_NEW + 0.20 * late + 0.55 * value / 100)))  # thieves: clean history, dear tools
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


rng = random.Random(3)
weeks = [week(rng, relation=min(1.0, max(0.0, (t - START) / SPAN))) for t in range(1, 29)]
w = fit([r for wk in weeks[:8] for r in wk])
scores = sorted((risk(w, r) for r in weeks[8] + weeks[9]), reverse=True)
limit = scores[2 * N // 26 - 1]  # the 1 in 26 it likes least, without a label


def caught(t):
    """Of the bad rentals of week t, the share the check declines, and the share of all requests it declines."""
    rows = weeks[t - 1]
    declined = [r for r in rows if risk(w, r) >= limit]
    return 100 * sum(r[2] for r in declined) / sum(r[2] for r in rows), 100 * len(declined) / N


series = {t: caught(t) for t in range(11, 29)}
mean = lambda a, b: sum(series[t][0] for t in range(a, b + 1)) / (b - a + 1)  # noqa: E731
assert [round(series[t][0]) for t in (11, 14, 20, 28)] == [33, 31, 22, 13], [round(series[t][0]) for t in (11, 14, 20, 28)]
assert (round(mean(11, 14)), round(mean(25, 28))) == (31, 15)
# Over 40 other samples (seeds 0 to 39, the same set-up): weeks 11 to 14 catch 31 (26 to 35), weeks 25 to 28 catch 15 (13 to 18).
assert 26 <= mean(11, 14) <= 35 and 13 <= mean(25, 28) <= 18
assert all(3.0 <= series[t][1] <= 4.6 for t in series)  # it declines about 3.8 in 100 requests in every week, as chosen


def picture(last, mark=None):
    return plot(
        ("week of the rental", 10, 28),
        ("of 100 (%)", 0, 100),
        points=[point(last, series[last][0], mark=mark or "now")],
        lines=[
            line([(11, 100), (last, 100)], name="in time"),
            line([(t, series[t][0]) for t in range(11, last + 1)], name="caught", mark="now"),
        ],
    )


step(
    "Weeks 11 to 14: answered within 50 ms, and 31 of 100 bad rentals caught.",
    picture(14),
)
step(
    "To week 20: still in time, no service alert. 22 of 100 caught in week 20, and it jumps about.",
    picture(20),
)
step(
    "To week 28: still in time, 15 of 100 caught in weeks 25 to 28. Over 40 samples, 31 became 15.",
    picture(28),
)
