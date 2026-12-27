"""When a day's frauds become known: disputes over 120 days, and early fraud warnings within the first week. The
shares are assumed."""

from visuals import column, line, plot, point, still

DISPUTES = [(0, 0), (7, 15), (14, 35), (30, 65), (60, 90), (90, 97), (120, 100)]  # assumed, % of a day's frauds
WARNINGS = [(0, 0), (3, 40), (7, 60), (120, 60)]  # assumed: 6 frauds in 10 get a warning within a week


def at(points, day):
    return next(y for x, y in points if x == day)


assert at(DISPUTES, 30) == 65 and at(DISPUTES, 60) == 90 and at(WARNINGS, 7) == 60
assert 100 - at(DISPUTES, 60) == 10  # trained at 60 days, 1 fraud in 10 is still marked good

still(
    "Of a day's frauds, disputes show 65 in 100 by day 30, 90 by 60, all by 120; warnings 60 by day 7.",
    column(plot(
        ("days after payment", 0, 120),
        ("frauds known (%)", 0, 100),
        points=[point(60, 90, label="60 days", mark="now"), point(7, 60)],
        lines=[line(DISPUTES, name="disputes"), line(WARNINGS, name="warnings")],
    )),
)
