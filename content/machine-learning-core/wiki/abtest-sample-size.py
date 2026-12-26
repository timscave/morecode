"""How many renters each group needs to find a rise in the booking rate 4 times in 5 (or 9 in 10),
at a 5% risk of a false winner: half the rise takes four times the renters."""

from statistics import NormalDist

from visuals import column, line, plot, point, still

BASE = 0.10  # the booking rate of the old ranking
WEEK = 250  # thousand renters a group in a week, half of 500,000
Z = NormalDist().inv_cdf
ALPHA = 0.05


def renters(rise, power):
    """Renters in each group to find a rise of `rise` points, two-sided at 5%, with that power."""
    a, b = BASE, BASE + rise / 100
    return (Z(1 - ALPHA / 2) + Z(power)) ** 2 * (a * (1 - a) + b * (1 - b)) / (rise / 100) ** 2


assert round((Z(0.975) + Z(0.8)) ** 2, 2) == 7.85
need = {rise: round(renters(rise, 0.8), -2) for rise in (1, 0.5, 0.25, 0.1)}
assert need == {1: 14_700, 0.5: 57_800, 0.25: 228_600, 0.1: 1_419_100}
assert need[0.25] / 1_000 < WEEK < renters(0.25, 0.9) / 1_000  # a week finds 0.25 at 80%, not at 90%
assert 3.9 < need[0.5] / need[1] < 4.1 and 3.9 < need[0.25] / need[0.5] < 4.0  # about 4 times


still(
    "Renters needed in each group: 14,700 to find +1 point, 57,800 for +0.5 and 228,600 for +0.25. A week has 250,000.",
    column(
        plot(
            ("rise (points)", 0, 1.25),
            ("renters a group (k)", 0, 300),
            points=[point(rise, need[rise] / 1_000, label=f"{need[rise]:,.0f}", mark="now" if rise == 0.5 else None) for rise in (1, 0.5, 0.25)],
            lines=[
                line(lambda x: renters(x, 0.8) / 1_000 if x > 0.05 else 10_000),
                line([(0, WEEK), (1.25, WEEK)], name="one week", dashed=True),
            ],
        ),
        title="From a booking rate of 10%",
        note="5% risk of a false winner, found 4 times in 5",
    ),
)
