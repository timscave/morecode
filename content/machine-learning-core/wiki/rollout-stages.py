"""A new version meets requests in steps: it answers in the shadow, then decides for 1%, 10%, 50% and all of them.
v6 and v7 are those of rollout-version. In the shadow v7's answers are logged and change nothing: against v6's they
tell on which requests the two differ, and nothing of what a renter would have done."""

import math
import random

from visuals import bars, step

# Assumed, and a sample: 4,000 rentals a week of which about 1 in 20 go bad (Borrowbench's rate is 1 in 1,000).
N, START, SPAN = 4000, 14, 16
LN70, LN300 = math.log(70), math.log(300)
A_OLD, A_NEW = -4.1, -3.9068463630974293
REQUESTS = 10_400  # a day's requests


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



rng = random.Random(15)
weeks = [week(rng, min(1.0, max(0.0, (t - START) / SPAN))) for t in range(1, 35)]


def version(first, last, latest):
    w = fit([r for wk in weeks[first - 1 : last] for r in wk])
    rows = [r for t in latest for r in weeks[t - 1]]
    return w, sorted((risk(w, r) for r in rows), reverse=True)[len(rows) // 26 - 1]


v6, v7 = version(1, 8, (9, 10)), version(23, 28, (33, 34))
rows = weeks[33]  # the requests of week 34, the week of the shadow
old = [risk(v6[0], r) >= v6[1] for r in rows]
new = [risk(v7[0], r) >= v7[1] for r in rows]
differ = sum(a != b for a, b in zip(old, new))
new_only = sum(b and not a for a, b in zip(old, new))  # v7 would decline, v6 approved: the rental happens
old_only = sum(a and not b for a, b in zip(old, new))  # v6 declined, v7 would approve: no rental, no label
# Over 20 samples the two differ on 3.0 of 100 requests (2.0 to 3.8).
assert (differ, new_only, old_only) == (134, 59, 75), (differ, new_only, old_only)
assert differ == new_only + old_only
assert round(100 * differ / N) == 3  # about 3 of 100 requests; over 20 samples 3.0 (2.0 to 3.8)


def stage(sees, decides, mark):
    return bars(
        ("v6 decides", 100 - decides, f"{100 - decides}%", "shield"),
        ("v7 sees", sees, f"{sees}%", "server", mark),
        ("v7 decides", decides, f"{decides}%", "shield", mark),
    )


step("v6 decides for every request. v7 is trained and approved, and has seen none yet.", stage(0, 0, None))
step(
    f"**Shadow.** v7 answers and is logged, nobody sees it. It differs from v6 on {differ} of 4,000 requests.",
    stage(100, 0, "now"),
)
step("**1%.** v7 decides 104 requests a day. A crash shows in hours; 5 fallbacks in 100, not 1, in 2.2 days.", stage(1, 1, "now"))
step("**10%.** 1,040 requests a day. v6 still answers the other 90 in 100, and a person can stop it.", stage(10, 10, "now"))
step("**50%.** Half of the requests, as in an A/B test: the share to read quality from, over weeks.", stage(50, 50, "now"))
step("**All.** v7 decides every request; v6 stays stored and ready while claims are still to come.", stage(100, 100, "done"))
