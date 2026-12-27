"""Harmless posts flagged as harassment, for each group of speakers at Pebblepost: the average hides one group. The
rates are assumed."""

from visuals import column, records, still

GROUPS = [("standard English", 0.70, 0.8), ("regional dialect", 0.10, 4.0), ("Spanish", 0.20, 1.0)]  # share, per 1,000
AVERAGE = round(sum(share * rate for _, share, rate in GROUPS), 2)
assert AVERAGE == 1.16 and abs(sum(s for _, s, _ in GROUPS) - 1) < 1e-9

still(
    "Assumed rates: 1.16 in 1,000 on average, 4.0 in the dialect's posts. The paper's were 46 and 9 in 100.",
    column(
        records(
            ["speakers", "posts", "flagged"],
            [[name, f"{round(100 * share)}%", rate] for name, share, rate in GROUPS] + [["all", "100%", AVERAGE]],
            focus="flagged",
            now=1,
        ),
        title="Harmless posts flagged, per 1,000",
    ),
)
