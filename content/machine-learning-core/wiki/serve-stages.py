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
# tool's fit with its own noise, the cheap one a lot and the big one little. These scores are made up,
# not from a real model. The big model's score of a tool is drawn first, and the cheap one's is drawn
# from it: with the noises, they are correlated exactly as two noisy readings of one fit.
FIT, NOISE_CHEAP, NOISE_BIG = 4.5, 2.0, 0.5
SD_BIG = (1 + NOISE_BIG**2) ** 0.5
SLOPE = 1 / (1 + NOISE_BIG**2)  # what the cheap score takes from the big one
SD_REST = (1 + NOISE_CHEAP**2 - SLOPE) ** 0.5


def searches(seed, count):
    """The share of searches where the booked tool is in the cheap model's 500, and in the top 5 of
    the big model alone, of both together, and of the cheap model alone."""
    rng = random.Random(seed)
    gauss = rng.gauss
    kept = top_big = top_both = top_cheap = 0
    for _ in range(count):
        big = [gauss(0, SD_BIG) for _ in range(TOOLS - 1)]
        cheap = [SLOPE * b + gauss(0, SD_REST) for b in big]
        booked_cheap, booked_big = FIT + gauss(0, NOISE_CHEAP), FIT + gauss(0, NOISE_BIG)
        above = sum(c > booked_cheap for c in cheap)
        top_cheap += above < TOP
        top_big += sum(b > booked_big for b in big) < TOP
        if above < KEEP:  # the booked tool is among the 500 the cheap model keeps
            kept += 1
            cut = sorted(cheap)[-(KEEP - 1)]  # the other 499 it keeps
            top_both += sum(b > booked_big for b, c in zip(big, cheap) if c >= cut) < TOP
    return kept / count, top_big / count, top_both / count, top_cheap / count


SEARCHES = 1_000
kept, top_big, top_both, top_cheap = searches(21, SEARCHES)
assert top_both <= kept  # the whole cannot find what the first stage dropped
again = searches(22, 500)  # another run, to see that the numbers are the usual ones
assert again[2] <= again[0]
assert [round(100 * v) for v in (kept, top_big, top_both, top_cheap)] == [80, 97, 79, 11]
assert abs(again[0] - kept) < 0.03 and abs(again[1] - top_big) < 0.02 and abs(again[3] - top_cheap) < 0.04

s = scene(wide=(680, 140), narrow=(340, 330))
FIGURES = [("near", "table", "5,000", "near a renter", 40), ("kept", "table", "500", "kept", 290), ("first", "table", "5", "shown first", 520)]
for i, (id, icon, figure, what, x) in enumerate(FIGURES):
    s.part(id, icon, at(x, 74, 0.9, beside=True), at(60, 42 + i * 120, 0.9, beside=True), name=figure, note=what, big=True)
s.wire("cheap", "near", "kept", label="cheap: 10 ms", points=[(160, 40), (260, 40)], label_at=(160, 28), narrow={"points": [(60, 78), (60, 126)], "label_at": (76, 106)})
s.wire("big", "kept", "first", label="big: 20 ms", points=[(400, 40), (490, 40)], label_at=(400, 28), narrow={"points": [(60, 198), (60, 246)], "label_at": (76, 226)})
still(
    f"Booked tool in the top 5, in {SEARCHES:,} simulated searches with assumed scores. It is among the cheap model's 500 in {kept:.0%} of them, and the whole cannot do better.",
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
