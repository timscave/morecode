"""How a grader is fooled, as one paper measured it in 2023 on three judges, A, B and C: a padded answer
judged better, and the same verdict after swapping the order of two similar answers. Their
numbers, not ours; the fix, asking both ways, is counted for Tidewell."""

from visuals import bars, column, records, still

PADDED = [("Judge A", 91.3), ("Judge B", 91.3), ("Judge C", 8.7)]  # of 23 answers, padded with a repeated list
SAME = [("Judge A", 23.8), ("Judge B", 46.2), ("Judge C", 65.0)]  # of 80 pairs, the verdict after swapping
assert round(0.913 * 23) == 21 and round(0.087 * 23) == 2
assert round(0.238 * 80) == 19 and round(0.462 * 80) == 37 and round(0.65 * 80) == 52
assert 2 * 120 == 240  # two calls for each of 120 comparisons

still(
    "Measured in 2023 by one paper: how often a padded answer wins, and how often a verdict survives swapping the order of two similar answers.",
    column(
        bars(*[(name, v, f"{v}%", None, "bad" if v > 50 else None) for name, v in PADDED]),
        title="A padded answer wins",
        note="23 answers",
    ),
    column(
        bars(*[(name, v, f"{v}%", None, "done" if v > 60 else None) for name, v in SAME]),
        title="The verdict survives a swap",
        note="80 pairs of similar answers",
    ),
    column(
        records(["call", "shows"], [["1", "old, then new"], ["2", "new, then old"], ["win", "only if both agree"]], focus="shows"),
        title="Ask both ways",
        note="2 calls a pair: 240 for 120",
    ),
)
