"""When renters in one group change what the other group gets, and when a test can't be done in
time: what to do instead."""

from statistics import NormalDist

from visuals import column, records, still

Z = NormalDist().inv_cdf
RENTALS_A_DAY = 10_000
# The rental check: could a test show 1 bad rental in 1,000 falling to 0.8 in 1,000?
a, b = 0.001, 0.0008
per_group = (Z(0.975) + Z(0.8)) ** 2 * (a * (1 - a) + b * (1 - b)) / (a - b) ** 2
days = per_group / (RENTALS_A_DAY / 2)
assert round(per_group, -3) == 353_000 and round(days) == 71
weeks = (days + 28) / 7  # and 4 more weeks for the last claims
assert round(weeks) == 14

still(
    f"Both groups book from the same tools, so one changes what the other finds. The rental check would need {round(weeks)} weeks.",
    column(
        records(["case", "why a split fails"], [["shared tools", "B takes A's tools"], ["rental check", f"{round(weeks)} weeks"], ["new terms", "all at once"]]),
        title="Why splitting renters fails",
    ),
    column(
        records(["case", "instead"], [["shared tools", "split by city"], ["rental check", "a long holdout"], ["new terms", "before & after"]], focus="instead"),
        title="What to do instead",
    ),
)
