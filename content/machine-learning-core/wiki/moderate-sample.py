"""How many views Pebblepost has to label to measure views of harmful posts, about 1 in 1,000, with a 95% interval.
The intervals are Wilson's; the 15 s a view is an assumption."""

import math

from visuals import column, records, still

RATE, SECONDS = 0.001, 15


def wilson(found, n, z=1.96):
    p = found / n
    middle = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return middle - half, middle + half


ROWS = []
for n in (10_000, 100_000, 400_000):
    found = round(RATE * n)
    low, high = wilson(found, n)
    ROWS.append((n, found, f"{1000 * low:.2f}–{1000 * high:.2f}", round(n * SECONDS / 3600)))
assert [r[2] for r in ROWS] == ["0.54–1.84", "0.82–1.22", "0.91–1.10"]
assert [r[3] for r in ROWS] == [42, 417, 1_667]

# A rare harm: threats seen in 1 view in 20,000. The week's 100,000 random views hold about 5, known only to a factor of
# about 2 either way, and 7 weeks in 1,000 find none. Pebblepost draws more views where the model's chance is high and
# weights each by 1 ÷ its chance of being drawn, which needs every view's chance above 0.
THREATS = 100_000 / 20_000
low, high = wilson(THREATS, 100_000)
assert THREATS == 5 and (f"{10_000 * low:.2f}", f"{10_000 * high:.2f}") == ("0.21", "1.17")
assert round(1000 * math.exp(-THREATS)) == 7

still(
    "To tell 1 in 1,000 within about a fifth, label about 100,000 random views: 417 hours at 15 s each.",
    column(
        records(
            ["views", "found", "in 1,000", "hours"],
            [[f"{n:,}", found, interval, f"{hours:,}"] for n, found, interval, hours in ROWS],
            focus="in 1,000",
            now=1,
        ),
        title="A random sample of views",
        note="95% intervals around 1 harmful view in 1,000. Assumed: 15 s to label a view.",
    ),
)
