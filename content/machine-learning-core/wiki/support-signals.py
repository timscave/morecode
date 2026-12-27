"""Five ways to measure Kettlebay's answers when nobody labelled them, with what each misses. The counts are
assumptions; the interval is worked out."""

import math

from visuals import column, records, still

READ, GOOD = 200, 172  # conversations people read in a week, drawn at random, and those they judged good


def wilson(k, n, z=1.959964):
    p = k / n
    middle = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return middle - half, middle + half


low, high = wilson(GOOD, READ)
assert (round(100 * GOOD / READ), round(100 * low, 1), round(100 * high, 1)) == (86, 80.5, 90.1)
WEEK = 8_000 * 7
assert WEEK == 56_000

still(
    "Assumed: people judge 172 of 200 good, 80.5% to 90.1%; the other signals each miss something.",
    column(
        records(
            ["signal", "it misses"],
            [
                ["200 read a week", "under 5 points"],
                ["a model grader", "its own errors"],
                ["solved, 7 days", "who gave up"],
                ["thumbs, 4 in 100", "how often"],
                ["an A/B test", "weeks to run"],
            ],
            focus="it misses",
            now=0,
        ),
        title="Answers nobody labelled",
    ),
)
