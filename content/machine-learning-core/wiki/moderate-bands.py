"""Who decides on a harassment post at Pebblepost: the model alone above one threshold, a person between two, nothing
below. The expected posts of a day in each band, and the people the middle band takes."""

from math import comb, factorial

from visuals import column, records, still

# Assumed: 20 million posts a day, 1 in 1,000 harassment. The harassment model's scores on a day's posts follow made-up
# curves: Beta(6, 2) for harassment, and for the other posts Beta(1, 12), with 1 in 1,000 of them (jokes among
# friends, quotes, news) on Beta(2, 3). Integer shapes make the shares exact sums, so no sampling and no seed.
POSTS, HARMFUL = 20_000_000, 20_000
OTHER = POSTS - HARMFUL


def above(x, a, b):
    """The share of Beta(a, b) above x: for whole a and b, the chance of fewer than a successes in a + b − 1 tries."""
    n = a + b - 1
    return sum(comb(n, k) * x**k * (1 - x) ** (n - k) for k in range(a))


def density(x, a, b):
    return x ** (a - 1) * (1 - x) ** (b - 1) * factorial(a + b - 1) / (factorial(a - 1) * factorial(b - 1))


def harmful_above(x):
    return HARMFUL * above(x, 6, 2)


def other_above(x):
    return OTHER * (0.999 * above(x, 1, 12) + 0.001 * above(x, 2, 3))


def chance(x):
    """The share of posts with score x that are harassment: what a calibrated score says."""
    h = HARMFUL * density(x, 6, 2)
    return h / (h + OTHER * (0.999 * density(x, 1, 12) + 0.001 * density(x, 2, 3)))


SCORES = [round(0.001 * k, 3) for k in range(1, 1000)]
# A person looks from a chance of 0.2: a missed harassment post costs 5 reviews (moderate-threshold.py).
LOW = next(x for x in SCORES if chance(x) >= 0.2)
# The model removes alone where the posts it removes are harassment at least 95 times in 100: a precision asked for.
HIGH = next(x for x in SCORES if harmful_above(x) / (harmful_above(x) + other_above(x)) >= 0.95)
assert (LOW, HIGH) == (0.542, 0.825) and (round(chance(LOW), 2), round(chance(HIGH), 2)) == (0.2, 0.9)

ALONE = (round(harmful_above(HIGH)), round(other_above(HIGH)))
PERSON = (round(harmful_above(LOW) - harmful_above(HIGH)), round(other_above(LOW) - other_above(HIGH)))
NOTHING = (HARMFUL - ALONE[0] - PERSON[0], OTHER - ALONE[1] - PERSON[1])
assert ALONE == (7_073, 372) and PERSON == (11_027, 6_369) and NOTHING[0] == 1_900
assert round(100 * ALONE[0] / sum(ALONE), 1) == 95.0 and sum(ALONE) == 7_445


SECONDS, HOURS_A_DAY = 30, 5  # assumed: 30 s a post, and at most 5 hours of review a person a day
QUEUE = sum(PERSON)
assert QUEUE == 17_396 and round(100 * PERSON[0] / QUEUE) == 63  # 63 in 100 of them are harassment
HOURS = QUEUE * SECONDS / 3600
assert (round(HOURS), round(HOURS / HOURS_A_DAY)) == (145, 29)
assert (round(3 * HOURS), round(3 * HOURS / HOURS_A_DAY)) == (435, 87)  # a day with three times the posts

still(
    "Harassment alone, a day: 7,445 removed by the model, 17,396 to people, 1,900 missed.",
    column(
        records(
            ["who", "harassment", "other"],
            [["model ≥ 0.90", f"{ALONE[0]:,}", f"{ALONE[1]:,}"], ["person ≥ 0.20", f"{PERSON[0]:,}", f"{PERSON[1]:,}"], ["nothing", f"{NOTHING[0]:,}", f"{NOTHING[1] / 1e6:.2f}M"]],
            now=1,
        ),
        title="Harassment, by chance",
    ),
    column(
        records(
            ["to people", "a day"],
            [["posts", f"{QUEUE:,}"], ["hours at 30 s", f"{HOURS:.0f}"], ["people at 5 h", f"{HOURS / HOURS_A_DAY:.0f}"], ["3 times the posts", f"{3 * HOURS / HOURS_A_DAY:.0f} people"]],
            now=3,
        ),
        title="People for harassment",
        note="Assumed: 30 s a post, 5 hours of review a person a day. Other harms add to these.",
    ),
)
