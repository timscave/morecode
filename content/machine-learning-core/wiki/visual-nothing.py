"""When nothing is close enough: Settlewood says "nothing close" when the best cosine is under a threshold. The
threshold is chosen on labelled validation photos, to keep results for 95 in 100 photos of what it sells, and then
measured on test photos it didn't see."""

import random

from visuals import column, line, plot, point, still

# Assumed: the best cosine of a shopper's photo of a product Settlewood sells, and of a photo of something it doesn't
# sell (a bicycle, a dog, a blurred floor), each drawn from a normal curve. 400 of each to choose, 400 more to measure.
SOLD, OTHER, EACH = (0.80, 0.07), (0.55, 0.09), 400
rng = random.Random(9)


def photos(mean_spread):
    return [round(rng.gauss(*mean_spread), 3) for _ in range(EACH)]


VALIDATION = (photos(SOLD), photos(OTHER))
TEST = (photos(SOLD), photos(OTHER))
THRESHOLDS = [round(0.50 + 0.01 * k, 2) for k in range(51)]


def shown(cosines, t):
    """The share given results, in %."""
    return round(100 * sum(c >= t for c in cosines) / len(cosines), 1)


# The highest threshold that keeps results for at least 95 in 100 validation photos of what Settlewood sells.
T = max(t for t in THRESHOLDS if shown(VALIDATION[0], t) >= 95)
assert T == 0.69
TEST_SOLD, TEST_OTHER = shown(TEST[0], T), shown(TEST[1], T)
assert (shown(VALIDATION[0], T), shown(VALIDATION[1], T)) == (95.0, 6.2)
assert (TEST_SOLD, TEST_OTHER) == (94.5, 5.5)  # on the test photos: 94.5 in 100 keep results, 5.5 in 100 others get some
# Over seeds 0 to 999, 95 in 100 runs choose 0.67 to 0.70; on the test photos 92 to 98 in 100 sold things get results,
# and 4 to 11 in 100 other things, 7 in the middle run: seed 9's 5.5 is on the low side, as the page says.

# Each line is drawn from the highest threshold down, so that its name is written at 0.5, where the two are apart;
# the axis starts at 0.45, so that the names are clear of it.
SOLD_LINE = [(t, shown(TEST[0], t)) for t in reversed(THRESHOLDS)]
OTHER_LINE = [(t, shown(TEST[1], t)) for t in reversed(THRESHOLDS)]

still(
    "Chosen on validation photos: 0.69. On test photos 94.5% of sold things get results, and 5.5% of the others.",
    column(
        plot(
            ("threshold", 0.45, 1.0),
            ("given results (%)", 0, 100),
            points=[point(T, TEST_SOLD, label="94.5", mark="now"), point(T, TEST_OTHER, label="5.5", mark="now")],
            lines=[line(SOLD_LINE, name="sold"), line(OTHER_LINE, name="not sold")],
        ),
        title="Test photos, best cosine",
        note="Assumed cosines: 400 photos of each kind to choose and 400 more to measure.",
    ),
)
