"""A search over the 5,000 tools near a renter: a cheap model keeps 500 and an expensive one puts them
in order. The booked tool has to be among the 500, so the cheap model's recall bounds the whole."""

import random

from visuals import at, column, records, scene, still

TOOLS, KEEP, TOP = 5_000, 500, 5
CHEAP_MS, BIG_MS = 0.002, 0.04  # assumed: milliseconds to score one tool with each model
ALL_BIG = TOOLS * BIG_MS
CHEAP_ALL = TOOLS * CHEAP_MS
TWO_STAGE = CHEAP_ALL + KEEP * BIG_MS
assert (round(ALL_BIG), round(CHEAP_ALL), round(TWO_STAGE)) == (200, 10, 30)

# Assumed: a searcher books one tool, which fits them by FIT above the average tool; each model sees a
# tool's fit with its own noise, the cheap one a lot and the big one little.
FIT, NOISE_CHEAP, NOISE_BIG = 4.5, 2.0, 0.5


def searches(seed, count):
    """The share of searches where the booked tool is in the cheap model's 500, and in the top 5 of
    the big model alone, of both together, and of the cheap model alone."""
    rng = random.Random(seed)
    kept = top_big = top_both = top_cheap = 0
    for _ in range(count):
        fit = [rng.gauss(0, 1) for _ in range(TOOLS - 1)]
        cheap = [f + rng.gauss(0, NOISE_CHEAP) for f in fit]
        big = [f + rng.gauss(0, NOISE_BIG) for f in fit]
        booked_cheap, booked_big = FIT + rng.gauss(0, NOISE_CHEAP), FIT + rng.gauss(0, NOISE_BIG)
        above = sum(c > booked_cheap for c in cheap)
        top_cheap += above < TOP
        top_big += sum(b > booked_big for b in big) < TOP
        if above < KEEP:  # the booked tool is among the 500 the cheap model keeps
            kept += 1
            rest = sorted(range(TOOLS - 1), key=lambda i: -cheap[i])[: KEEP - 1]
            top_both += sum(big[i] > booked_big for i in rest) < TOP
    return kept / count, top_big / count, top_both / count, top_cheap / count


kept, top_big, top_both, top_cheap = searches(21, 300)
assert top_both <= kept  # the whole cannot find what the first stage dropped
others = [searches(seed, 150) for seed in range(30, 34)]
assert all(both <= k for k, _, both, _ in others)
assert [round(100 * v) for v in (kept, top_big, top_both, top_cheap)] == [77, 95, 76, 13]
assert all(0.74 <= k <= 0.81 and 0.94 <= b <= 1 and 0.07 <= c <= 0.14 for k, b, _, c in others)

s = scene(wide=(680, 140), narrow=(340, 330))
FIGURES = [("near", "table", "5,000", "near a renter", 40), ("kept", "table", "500", "kept", 290), ("first", "table", "5", "shown first", 520)]
for i, (id, icon, figure, what, x) in enumerate(FIGURES):
    s.part(id, icon, at(x, 74, 0.9, beside=True), at(60, 42 + i * 120, 0.9, beside=True), name=figure, note=what, big=True)
s.wire("cheap", "near", "kept", label="cheap: 10 ms", points=[(160, 40), (260, 40)], label_at=(160, 28), narrow={"points": [(60, 78), (60, 126)], "label_at": (76, 106)})
s.wire("big", "kept", "first", label="big: 20 ms", points=[(400, 40), (490, 40)], label_at=(400, 28), narrow={"points": [(60, 198), (60, 246)], "label_at": (76, 226)})
still(
    f"Booked tool in the top 5, in 300 simulated searches. It is among the cheap model's 500 in {kept:.0%} of them, and the whole cannot do better.",
    column(s.draw(now=["cheap", "big"])),
    column(
        records(
            ["way", "time", "top 5"],
            [["big on 5,000", f"{ALL_BIG:.0f} ms", f"{top_big:.0%}"], ["cheap, then big", f"{TWO_STAGE:.0f} ms", f"{top_both:.0%}"], ["cheap only", f"{CHEAP_ALL:.0f} ms", f"{top_cheap:.0%}"]],
            focus="top 5",
            now=1,
        ),
        title="The three ways",
    ),
)
