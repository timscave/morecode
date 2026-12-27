"""Rain, a football night in Porto and a new city, Bologna, in week 5. The range's coverage without the feature that
says so and with it; and Bologna, with Bristol's model, before it has orders of its own."""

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

model, dry, plain = Model(), Model(("match",)), Model(("rain",))  # every feature; no rain; no match night
rain = [o for o in LATER if o["rain"]]
night = [o for o in LATER if o["match"]]
assert (len(rain), len(night)) == (1_000, 110)
RAIN, NIGHT = (dry.covered(rain), model.covered(rain)), (plain.covered(night), model.covered(night))
assert RAIN == (68.3, 80.8) and NIGHT == (67.3, 80.9)

# Bologna opens in week 5: 100 orders a day in the sample, and no history. Spoonrun uses Bristol's model, and a range
# set in advance from 2 to 98 in 100 of all the misses of weeks 1 to 4, as wide as it is unsure.
BOLOGNA = orders(random.Random(SEED + 2000), range(29, 36), per_day=100, cities=(("Bologna", 1.0),), rain_days={30, 33})
for o in BOLOGNA:
    o["city"] = "Bristol"  # its minutes are Bologna's; the model takes it for Bristol
low, high = quantile(model.misses, 0.02), quantile(model.misses, 0.98)
wide = round(100 * sum(low <= o["total"] - model.middle(o) <= high for o in BOLOGNA) / len(BOLOGNA), 1)
late_by = sum(o["total"] - model.middle(o) for o in BOLOGNA) / len(BOLOGNA)
assert (model.covered(BOLOGNA), wide, round(late_by, 1)) == (55.6, 93.3, 6.6)
# Seeds 0 to 99, medians: rain 68.8% and 79.5%, a match night 67.9% and 79.1%, Bologna 56.6% and 92.4%.

still(
    "Without the feature, rain and a match night: about 68 in 100; with it, 81. Bologna: 55.6.",
    column(
        records(["week 5", "without", "with"], [["rain", f"{RAIN[0]}%", f"{RAIN[1]}%"], ["match night", f"{NIGHT[0]}%", f"{NIGHT[1]}%"]], focus="with"),
        title="Rain and football",
    ),
    column(
        records(["Bologna", "inside"], [["Bristol's range", f"{model.covered(BOLOGNA)}%"], ["2 to 98 in 100", f"{wide}%"]], focus="inside", now=0),
        title="A new city",
    ),
)
