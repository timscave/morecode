"""When Bidnook's labels are known: a click within minutes, a purchase over days. A model of purchases trained on the
last week's views sees only part of them. The shares are assumed."""

from visuals import column, line, plot, point, still

PURCHASES = [(0, 0), (1, 40), (3, 60), (7, 75), (14, 88), (30, 95)]  # assumed: % of a day's purchases known by then


def known(day):
    """The share known after so many days, along the straight pieces between the points."""
    for (a, ya), (b, yb) in zip(PURCHASES, PURCHASES[1:]):
        if a <= day <= b:
            return ya + (yb - ya) * (day - a) / (b - a)
    return PURCHASES[-1][1]


# Views of the last 7 days, as many each day: on average their purchases are this share known.
LAST_WEEK = sum(known(d + 0.5) for d in range(7)) / 7
assert round(LAST_WEEK) == 56 and known(30) == 95

still(
    "Assumed: clicks are known in minutes; purchases 40 in 100 in a day, 75 in 7, 95 in 30.",
    column(
        plot(
            ("days after the view", 0, 30),
            ("known (%)", 0, 100),
            points=[point(0, 100, label="clicks"), point(7, 75, label="7 days", mark="now")],
            lines=[line(PURCHASES, name="purchases")],
        ),
        title="Labels of one day's views",
    ),
)
