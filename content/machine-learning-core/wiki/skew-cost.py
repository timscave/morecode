"""What skew does to a check made from one feature, the average days late: it is fitted on some
renters, its limit chosen on others, and measured on 5,200 more, with the training job's numbers and
with the server's. The same again over many seeds says what is usual."""

import math
import random
import statistics

from visuals import column, line, plot, point, records, still

N = 5_200  # renters in each of the three sets: 5,200 requests are half of Borrowbench's 10,400 a day
DECLINE = N // 26  # Borrowbench declines 400 of 10,400 requests: 1 in 26


def renter(rng):
    """The days late of one renter's rentals (0 on time), and how late they really are."""
    count = rng.randint(4, 10)
    often = rng.random() ** 2 * 0.9
    usually = 1 + rng.random() * 3
    days = [max(1, round(rng.expovariate(1 / usually))) if rng.random() < often else 0 for _ in range(count)]
    return days, often * usually


def training_number(days):
    """The training job: an on-time return counts as 0 days."""
    return sum(days) / len(days)


def server_number(days):
    """The server's `AVG(days_late)`: an on-time return is empty and skipped; none late gives 0."""
    late = [d for d in days if d > 0]
    return sum(late) / len(late) if late else 0.0


def renters(rng, n):
    """(the training number, the server's number, went bad) for n renters. About 1 rental in 20 goes
    bad here, so that a set of 5,200 has enough of them: Borrowbench's rate is 1 in 1,000."""
    found = []
    for _ in range(n):
        days, real = renter(rng)
        bad = rng.random() < min(0.005 + 0.04 * real * real, 0.6)
        found.append((training_number(days), server_number(days), bad))
    return found


def fit(rows):
    """Logistic regression of `bad` on the training number, by Newton's method: weight and bias."""
    w = b = 0.0
    for _ in range(30):
        g0 = g1 = h00 = h01 = h11 = 0.0
        for x, _, y in rows:
            p = 1 / (1 + math.exp(-(w * x + b)))
            r, v = p - y, p * (1 - p)
            g0, g1, h00, h01, h11 = g0 + r * x, g1 + r, h00 + v * x * x, h01 + v * x, h11 + v
        det = h00 * h11 - h01 * h01
        dw, db = (h11 * g0 - h01 * g1) / det, (h00 * g1 - h01 * g0) / det
        w, b = w - dw, b - db
        if abs(dw) + abs(db) < 1e-9:
            break
    return w, b


def check(seed):
    """Fit on one set, choose the limit on a second, measure on a third that did neither."""
    rng = random.Random(seed)
    fitting, choosing, test = (renters(rng, N) for _ in range(3))
    w, b = fit(fitting)
    assert w > 0

    def chance(x):
        return 1 / (1 + math.exp(-(w * x + b)))

    # Decline the 1 in 26 that the check finds riskiest on the second set: a limit on its chance.
    cut = sorted((chance(x) for x, _, _ in choosing), reverse=True)[DECLINE - 1]
    days = (math.log(cut / (1 - cut)) - b) / w  # the same limit as a number of days late

    def measure(column):
        declined = [row for row in test if chance(row[column]) >= cut]
        caught = sum(row[2] for row in declined)
        return len(declined) / N, caught / len(declined), caught / sum(row[2] for row in test)

    return {"w": w, "b": b, "days": days, "train": measure(0), "server": measure(1), "test": test, "chance": chance, "cut": cut}


SEED = 11
shown = check(SEED)
(td, tp, tr), (sd, sp, sr) = shown["train"], shown["server"]
assert abs(sum(row[2] for row in shown["test"]) / N - 0.05) < 0.015  # about 1 rental in 20

# What is usual: the whole thing again with 60 other seeds.
many = [check(seed) for seed in range(100, 160)]
middle = {k: [statistics.median(r[k][i] for r in many) for i in range(3)] for k in ("train", "server")}
low = {k: [min(r[k][i] for r in many) for i in range(3)] for k in ("train", "server")}
high = {k: [max(r[k][i] for r in many) for i in range(3)] for k in ("train", "server")}

# Typical, over the 60 other seeds: about 4 in 100 declined with the training job's numbers against 18 with the
# server's; precision about halves, and recall more than doubles because so many more are declined.
assert all(0.03 <= r["train"][0] <= 0.052 and 0.15 <= r["server"][0] <= 0.24 for r in many)
assert all(r["server"][1] < r["train"][1] and r["server"][2] > r["train"][2] for r in many)
assert all(0.08 <= r["server"][1] <= 0.14 and 0.12 <= r["train"][1] <= 0.27 for r in many)
assert all(0.30 <= r["server"][2] <= 0.47 and 0.08 <= r["train"][2] <= 0.22 for r in many)
assert shown["train"][0] < 0.04 and shown["server"][0] > 0.15
assert round(sd / td, 1) == 4.6  # 4.6 times as many declined with the server's numbers

# The picture: 40 of the 5,200 test renters, every 130th from the 92nd, the training job's number against
# the server's. Of all 5,200, 13% are declined only on the server's numbers.
days = shown["days"]
ONLY_ALL = sum(train < days <= server for train, server, _ in shown["test"]) / N
assert round(100 * ONLY_ALL) == 13 and round(100 * sum(server == 0 for _, server, _ in shown["test"]) / N) == 35
rows = shown["test"][91::130]
assert len(rows) == 40
assert all(server >= train for train, server, _ in rows)
points = []
for train, server, _ in rows:
    same = server == train
    skew_only = train < days <= server
    points.append(point(round(train, 2), round(server, 2), "same number" if same else "different", mark="bad" if skew_only else None))
SAME = sum(server == train for train, server, _ in rows)
ONLY = sum(train < days <= server for train, server, _ in rows)
NEVER = sum(server == 0 for _, server, _ in rows)
assert (SAME, ONLY, NEVER) == (17, 5, 17), (SAME, ONLY, NEVER)  # all of the same are the never late, on the dot at 0, 0


def percent(x, digits=0):
    return f"{100 * x:.{digits}f}%"


still(
    f"40 of the 5,200 test renters; the lines are the limit, {days:.2f} days. {NEVER} never late are one dot. Ringed: declined only on the server's, {ONLY} of 40; {ONLY_ALL:.0%} of all 5,200.",
    column(
        plot(
            ("training job", 0, 4),
            ("server", 0, 9),
            points=points,
            lines=[
                line([(0, 0), (4, 4)], dashed=True),
                line([(days, 0), (days, 9)]),
                line([(0, days), (4, days)]),
            ],
            groups=("same number", "different"),
        ),
        title="One renter, two numbers",
    ),
    column(
        records(
            ["from", "declined", "precision", "recall"],
            [
                ["train", percent(td, 1), percent(tp), percent(tr)],
                ["serve", percent(sd, 1), percent(sp), percent(sr)],
            ],
            focus="declined",
            now=1,
        ),
        title="The check on 5,200 other renters",
    ),
)
