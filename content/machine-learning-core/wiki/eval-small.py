"""How sure 5 of 5 right leaves you, against 102 of 120: Wilson score intervals, 95%, which assume
the questions are independent draws from the kind of questions asked. Worked out here, then
asserted."""

from math import sqrt

from visuals import column, line, plot, point, records, still

Z = 1.959964


def wilson(k, n, z=Z):
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return centre - half, centre + half


five = wilson(5, 5)
whole = wilson(102, 120)
assert [round(100 * x, 1) for x in five + whole] == [56.6, 100.0, 77.5, 90.3]
assert round(0.85**5, 2) == 0.44  # a system right 85 times in 100 gets 5 of 5 in 44 tries in 100
assert round(0.025 ** (1 / 5), 3) == 0.478  # the exact lower bound for 5 of 5, in the fold

lo5, hi5 = (round(100 * x) for x in five)
lo, hi = (round(100 * x) for x in whole)
assert (lo5, hi5, lo, hi) == (57, 100, 78, 90)

still(
    f"Tidewell, 95% intervals: 5 of 5 right allows {lo5}% to {hi5}% of all questions; 102 of 120 allows {lo}% to {hi}%. Questions assumed to be drawn like the ones asked.",
    column(
        plot(
            ("share right (%)", 0, 100),
            ("test set", 0, 3),
            points=[point(100, 1, label="5 of 5", mark="now"), point(85, 2, label="102 of 120", mark="now")],
            lines=[
                line([(100 * five[1], 1), (100 * five[0], 1)]),
                line([(100 * whole[1], 2), (100 * whole[0], 2)]),
            ],
        ),
        title="Intervals",
    ),
    column(
        records(
            ["questions", "right", "interval"],
            [["5", "5 of 5", f"{lo5}% to {hi5}%"], ["120", "102 of 120", f"{lo}% to {hi}%"]],
            focus="interval",
        ),
        title="The same, as numbers",
    ),
)
