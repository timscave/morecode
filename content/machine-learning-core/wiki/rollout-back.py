"""A canary at 10% shows that v7 is twice as slow as v6 (assumed: 54 in 100 of its requests fall back, as in the lesson
on serving models), and the name `production` is moved back to v6. v6 answers because its model file, its
limit and its features are still there."""

import math
import random

from visuals import at, go, scene, step

# Assumed, and a sample: 4,000 rentals a week of which about 1 in 20 go bad (Borrowbench's rate is 1 in 1,000).
N, START, SPAN = 4000, 14, 16
LN70, LN300 = math.log(70), math.log(300)
A_OLD, A_NEW = -4.1, -3.9068463630974293
REQUESTS, CANARY = 10_400, 0.10
PER_HOUR = REQUESTS * CANARY / 24
HOURS = 100 / PER_HOUR  # until 100 requests of the canary are in: the alarm needs at least that many
assert round(PER_HOUR) == 43 and round(HOURS, 1) == 2.3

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
latest = weeks[32] + weeks[33]  # the requests of weeks 33 and 34
own = 100 * sum(risk(v6[0], r) >= v6[1] for r in latest) / len(latest)
borrowed = 100 * sum(risk(v6[0], r) >= v7[1] for r in latest) / len(latest)  # v6 with the limit of v7, which came from other scores
assert (round(own, 1), round(borrowed, 1), round(v6[1], 2), round(v7[1], 2)) == (4.3, 6.1, -1.37, -1.71)
# Over 20 samples (seeds 0 to 19) v6 with the limit of v7 declines 6.1 of 100 (5.3 to 6.9), and with its own 3.7 (3.1 to 4.2).

s = scene(wide=(680, 330), narrow=(340, 470))
s.part("router", "balancer", at(80, 165), at(170, 50), name="Router")
s.part("v6", "server", at(330, 70, badge=(0, -46)), at(100, 200, badge=(-45, -52)), name="v6", note="limit −1.4")
s.part("v7", "server", at(330, 250, badge=(0, -46)), at(255, 200, badge=(0, 85)), name="v7", note="limit −1.7")
s.part("registry", "database", at(590, 70), at(100, 390), name="Registry", note="files, limits")
s.part("features", "database", at(590, 250), at(255, 390), name="Features", note="days late, value")
s.wire("to6", "router", "v6", width=10, shift=(-14, 0), bend=200, narrow={"shift": (-14, 30), "bend": 125})
s.wire("to7", "router", "v7", width=3, shift=(14, 0), bend=200, narrow={"shift": (14, 0), "bend": 125})
s.wire("file", "registry", "v6")
s.wire("reads", "features", "v6", shift=(0, 20), bend=470, narrow={"leave": "top", "enter": "right", "shift": (-75, 0)})

step(
    "**10% canary.** The router sends 90 in 100 requests to v6 and 10 to v7: 43 an hour.",
    s.draw(now=["to6", "to7"], badges={"v7": "10%"}, moves=[go("to6", "to7")]),
)
step(
    f"v7 is twice as slow: 54 in 100 of its requests fall back. After 100 requests, {HOURS:.1f} hours: alarm.",
    s.draw(now=["to7"], bad=["v7"], badges={"v7": ("54 in 100 late", "bad")}),
)
step(
    "**Back.** `production` points to v6 again and all requests go there: a setting, not a deploy.",
    s.draw(now=["to6"], hidden=["to7"], bad=["v7"], badges={"v6": ("100%", "done")}, moves=[go("to6")]),
)
step(
    "v6 answers because it was kept: its file, its limit, and the features it reads are still there.",
    s.draw(done=["v6", "file", "reads"], badges={"v6": ("answering", "done")}, hidden=["to7"], moves=[go("file", "reads")]),
)
step(
    f"With v7's limit, v6 declines {borrowed:.1f} of 100 requests, not {own:.1f}: a limit goes with its version.",
    s.draw(bad=["v6", "file"], badges={"v6": (f"{borrowed:.1f} of 100", "bad")}, hidden=["to7"]),
)
