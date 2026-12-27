"""How Spoonrun's estimates are measured on week 5, which trained nothing: how far the middle time is off, how often
an order is later than the time on the list, and how often it lands inside the range at checkout."""

import math
import random

from visuals import column, records, still


# Spoonrun's made-up orders: a sample of 1 in 100, 500 a day in Bristol and Porto (3 in 5 in Bristol). Weeks 1 to 4
# (days 1 to 28) train, week 5 (days 29 to 35) is scored. Everything about how long a stage takes is made up.
BANDS = ["lunch", "afternoon", "dinner", "late"]
BAND_SHARE = [0.3, 0.15, 0.45, 0.1]
MIN_A_KM = {"Bristol": 2.6, "Porto": 3.0, "Bologna": 4.0}  # minutes of road a km, dry
SEED = 26  # a typical one of the seeds 0 to 99


def an_order(rng, day, city, rain, match):
    """One order: when and where, what is known when it is placed, and the minutes of its three stages."""
    band = rng.choices(BANDS, BAND_SHARE)[0]
    km = round(0.5 + 4.5 * rng.random() ** 1.5, 1)
    busy = {"lunch": 3, "afternoon": 1.5, "dinner": 4, "late": 1.5}[band] + (2 if match and band in ("dinner", "late") else 0)
    queue, left, limit = 0, 1.0, math.exp(-busy)  # orders already in the kitchen: Poisson
    while True:
        left *= rng.random()
        if left <= limit:
            break
        queue += 1
    night = match and band in ("dinner", "late")  # a football night: Porto's evening of a match
    kitchen = ((11 if city == "Bologna" else 8) + 1.0 * queue) * math.exp(rng.gauss(0, 0.3))
    wait = (2 + (2 if band == "dinner" else 0) + (1 if city == "Porto" else 0)) * (2.5 if rain else 1) * (1.8 if night else 1)
    courier = rng.expovariate(1 / wait)
    road = (2 + km * MIN_A_KM[city] * (1.4 if rain else 1)) * math.exp(rng.gauss(0, 0.15))
    return {"day": day, "city": city, "band": band, "km": km, "queue": queue, "rain": rain, "match": int(night),
            "kitchen": round(kitchen, 1), "courier": round(courier, 1), "road": round(road, 1), "total": round(kitchen + courier + road, 1)}


def orders(rng, days, per_day=500, cities=(("Bristol", 0.6), ("Porto", 0.4)), match_days=(), rain_days=None):
    found = []
    for d in days:
        if rain_days is None:
            rain = {c: rng.random() < (0.3 if c == "Bristol" else 0.2) for c, _ in cities}
        else:
            rain = {c: d in rain_days for c, _ in cities}
        for _ in range(per_day):
            c = rng.choices([c for c, _ in cities], [w for _, w in cities])[0]
            found.append(an_order(rng, d, c, rain[c], c == "Porto" and d in match_days))
    return found


TRAIN = orders(random.Random(SEED), range(1, 29), match_days={6, 13, 20})  # four weeks, three football nights in Porto
LATER = orders(random.Random(SEED + 1000), range(29, 36), match_days={34}, rain_days={30, 33})  # week 5: rain on two days


def features(o, use=("rain", "match")):
    """What is known when the order is placed: km of road, orders in the kitchen, the hour, the city, rain, a match."""
    return [1.0, o["km"], o["queue"], float(o["band"] == "dinner"), float(o["band"] == "lunch"), float(o["band"] == "late"),
            float(o["city"] == "Porto"), float(o["rain"]) if "rain" in use else 0.0, float(o["match"]) if "match" in use else 0.0]


def least_squares(rows, targets):
    k = len(rows[0])
    a = [[0.0] * (k + 1) for _ in range(k)]
    for x, t in zip(rows, targets):
        for i in range(k):
            if x[i] == 0:
                continue
            for j in range(k):
                a[i][j] += x[i] * x[j]
            a[i][k] += x[i] * t
    for i in range(k):
        a[i][i] += 1e-6
    for i in range(k):
        top = max(range(i, k), key=lambda r: abs(a[r][i]))
        a[i], a[top] = a[top], a[i]
        for r in range(i + 1, k):
            f = a[r][i] / a[i][i]
            if f:
                for c in range(i, k + 1):
                    a[r][c] -= f * a[i][c]
    w = [0.0] * k
    for i in reversed(range(k)):
        w[i] = (a[i][k] - sum(a[i][j] * w[j] for j in range(i + 1, k))) / a[i][i]
    return w


def quantile(values, p):
    values = sorted(values)
    i = p * (len(values) - 1)
    low = int(i)
    high = min(low + 1, len(values) - 1)
    return values[low] + (values[high] - values[low]) * (i - low)


class Model:
    """A linear model of the minutes, fitted on weeks 1 to 4, and the ends of a range from what it missed there: one
    range for all orders, or one for each city, hour, weather and match night."""

    def __init__(self, use=("rain", "match")):
        self.use = use
        self.w = least_squares([features(o, use) for o in TRAIN], [o["total"] for o in TRAIN])
        misses = [o["total"] - self.middle(o) for o in TRAIN]
        self.one = (quantile(misses, 0.1), quantile(misses, 0.9))
        groups = {}
        for o, miss in zip(TRAIN, misses):
            groups.setdefault(self.group(o), []).append(miss)
        self.each = {g: (quantile(m, 0.1), quantile(m, 0.9)) for g, m in groups.items()}
        self.misses = misses

    def middle(self, o):
        return sum(a * b for a, b in zip(self.w, features(o, self.use)))

    def group(self, o):
        return (o["city"], o["band"], o["rain"] if "rain" in self.use else 0, o["match"] if "match" in self.use else 0)

    def covered(self, rows, each=True):
        """The share of rows, in %, whose minutes are inside the range."""
        inside = 0
        for o in rows:
            low, high = self.each.get(self.group(o), self.one) if each else self.one
            inside += low <= o["total"] - self.middle(o) <= high
        return round(100 * inside / len(rows), 1)

model = Model()
off = sum(abs(o["total"] - model.middle(o)) for o in LATER) / len(LATER)
by_group = {}
for o, miss in zip(TRAIN, model.misses):
    by_group.setdefault(model.group(o), []).append(miss)
promise = {g: quantile(m, 0.75) for g, m in by_group.items()}  # the time on the list: 3 in 4 orders by then
late = sum(o["total"] - model.middle(o) > promise[model.group(o)] for o in LATER) / len(LATER)
inside = model.covered(LATER)
assert (round(off, 1), round(100 * late, 1), inside, len(LATER)) == (4.9, 25.5, 80.1, 3_500)

still(
    "Week 5: off by 4.9 minutes on average, 25.5% after the list's time, 80.1% inside the range.",
    column(
        records(
            ["measure", "target", "week 5"],
            [["off by, average", "low", f"{off:.1f} min"], ["after list time", "25%", f"{100 * late:.1f}%"], ["inside range", "80%", f"{inside}%"]],
            focus="week 5",
        ),
        title="Before it ships",
        note="3,500 orders of a sample, 1 in 100.",
    ),
    column(
        records(
            ["once used", "watch"],
            [["customers", "orders, cancels"], ["late orders", "refunds"], ["couriers", "minutes waiting"]],
        ),
        title="Once it is used",
    ),
)
