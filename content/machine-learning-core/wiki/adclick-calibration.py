"""Trained on every click and 1 view without a click in 10, the model says q, about 9 times too many clicks. Corrected
back to p, the clicks it expects in each band of chances on day 7 are close to those there were."""

import math
import random

from visuals import column, records, still

# Bidnook's made-up views, a sample of 1 in 100: 2 million a day. A view is an ad shown on a page: its ad (100 of them,
# 5 for each of 20 advertisers), the kind of page (8), the device and the position on the page. Whether it is clicked
# is drawn from a made-up rule: a base, the advertiser's and the ad's own effects, the page's, the device's, the
# position's, and +0.8 when the ad fits the page (a cookware ad on a recipe). About 1 view in 100 is clicked.
KINDS = ["recipes", "news", "sport", "travel", "money", "games", "health", "cars"]
POSITIONS = ["top", "middle", "bottom"]
POSITION_EFFECT = [0.5, 0.0, -0.6]  # on the log of the odds: the top multiplies them by e^0.5 = 1.65, the bottom by 0.55
DEVICE_EFFECT = [0.0, 0.25]  # phone, desktop
ADS, BASE, FIT_EFFECT = 100, -5.4, 0.8
VIEWS_A_DAY = 2_000_000
KEEP = 10  # training keeps every click and 1 view without a click in 10


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def made_up(seed=7):
    rng = random.Random(seed)
    advertiser = [rng.gauss(0, 0.4) for _ in range(ADS // 5)]
    ad = [round(advertiser[a // 5] + rng.gauss(0, 0.3), 3) for a in range(ADS)]
    page = [round(rng.gauss(0, 0.3), 3) for _ in KINDS]
    return ad, page


AD_EFFECT, PAGE_EFFECT = made_up()


def real_logit(a, k, d, p):
    return BASE + AD_EFFECT[a] + PAGE_EFFECT[k] + DEVICE_EFFECT[d] + POSITION_EFFECT[p] + (FIT_EFFECT if a % 8 == k else 0)


# Where views go: an ad on pages that fit it 3 times as often, phones 6 in 10, and the better an ad the more of its
# views at the top (a page sells one place; top places sell for more, and the better ads win them): 20 in 100 at the
# top for the worst ad, 60 for the best.
ORDER = {a: i / (ADS - 1) for i, a in enumerate(sorted(range(ADS), key=lambda a: AD_EFFECT[a]))}
SHARES = []
for a in range(ADS):
    top = 0.2 + 0.4 * ORDER[a]
    for k in range(len(KINDS)):
        for d in range(2):
            for p, s in enumerate([top, 0.4, 0.6 - top]):
                SHARES.append(((a, k, d, p), s * (0.3 if a % 8 == k else 0.1) * (0.6 if d == 0 else 0.4)))
TOTAL = sum(s for _, s in SHARES)


def a_day(rng):
    """(ad, page, device, position), views, clicks for each of the 4,800 kinds of view of one day."""
    found = []
    for key, s in SHARES:
        views = round(VIEWS_A_DAY * s / TOTAL)
        found.append((key, views, rng.binomialvariate(views, sigmoid(real_logit(*key)))))
    return found


def training():
    """Days 1 to 6, their clicks all in: every click, and each view without one kept with a chance of 1 in 10."""
    rng, sums = random.Random(1), {}
    for _ in range(6):
        for key, views, clicks in a_day(rng):
            v, c = sums.get(key, (0, 0))
            sums[key] = (v + views, c + clicks)
    keep = random.Random(11)
    return [(key, clicks + keep.binomialvariate(views - clicks, 1 / KEEP), clicks) for key, (views, clicks) in sums.items()], sums


def fit(rows, crossed, penalty=1.0, sweeps=25):
    """Logistic regression with a weight for each ad, kind of page, device and position (and, crossed, for each ad on
    each kind of page), by Newton steps on one group of weights at a time; a small penalty, fixed and not tuned."""
    groups = [lambda k: ("ad", k[0]), lambda k: ("page", k[1]), lambda k: ("device", k[2]), lambda k: ("position", k[3])]
    if crossed:
        groups.append(lambda k: ("ad × page", k[0], k[1]))
    w, b = {}, 0.0

    def z(key):
        return b + sum(w.get(g(key), 0.0) for g in groups)

    for _ in range(sweeps):
        ps = [sigmoid(z(k)) for k, _, _ in rows]
        b -= sum(v * p - c for (_, v, c), p in zip(rows, ps)) / sum(v * p * (1 - p) for (_, v, _), p in zip(rows, ps))
        for g in groups:
            ps = [sigmoid(z(k)) for k, _, _ in rows]
            slope, curve = {}, {}
            for (k, v, c), p in zip(rows, ps):
                x = g(k)
                slope[x] = slope.get(x, 0.0) + v * p - c
                curve[x] = curve.get(x, 0.0) + v * p * (1 - p)
            for x in slope:
                now = w.get(x, 0.0)
                w[x] = now - (slope[x] + penalty * now) / (curve[x] + penalty)
    return (lambda key: sigmoid(z(key))), w


def back(q):
    """The chance for a real view from what the model trained on the sample says: p = q / (q + 10 (1 − q))."""
    return q / (q + KEEP * (1 - q))


def log_loss(day, chance):
    """The mean over every view of a day: minus the log of the chance given to what happened."""
    total = sum(-(c * math.log(chance(k)) + (v - c) * math.log(1 - chance(k))) for k, v, c in day)
    return total / sum(v for _, v, _ in day)

ROWS, _ = training()
assert f"{back(0.0917):.4f}" == "0.0100"  # the example of the page
model, _ = fit(ROWS, True)
DAY7 = a_day(random.Random(7))  # trained nothing: used only for this check
BANDS = [("under 0.5", 0, 0.005), ("0.5 to 1", 0.005, 0.01), ("1 to 2", 0.01, 0.02), ("2 to 4", 0.02, 0.04), ("4 and up", 0.04, 1)]
TABLE = []
for name, low, high in BANDS:
    inside = [(k, v, c) for k, v, c in DAY7 if low <= back(model(k)) < high]
    TABLE.append([name, round(sum(v * model(k) for k, v, _ in inside)), round(sum(v * back(model(k)) for k, v, _ in inside)), sum(c for _, _, c in inside)])
said_q, said_p, there = (sum(row[i] for row in TABLE) for i in (1, 2, 3))
assert [row[1:] for row in TABLE] == [[19855, 2048, 2067], [43069, 4600, 4574], [61978, 7002, 6910], [39986, 4991, 4955], [6618, 932, 946]]
assert (said_q, said_p, there) == (171506, 19573, 19452) and (f"{said_q / there:.2f}", f"{said_p / there:.3f}") == ("8.82", "1.006")
# Over other seeds of the days and the sample (1 to 20), p expects 0.987 to 1.011 times the clicks there were.

still(
    "Day 7: q expects 8.82 times the clicks there were; p, corrected back, 1.006 times overall.",
    column(
        records(["p, in 100", "q says", "p says", "clicks"], [[n, f"{a:,}", f"{b:,}", f"{c:,}"] for n, a, b, c in TABLE] + [["all", f"{said_q:,}", f"{said_p:,}", f"{there:,}"]], now=5, focus="p says"),
        title="Expected and real clicks, day 7",
    ),
)
