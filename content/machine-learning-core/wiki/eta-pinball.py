"""Ten past deliveries like Nora's, and the average loss of each time the list could show, when a minute late costs
three minutes early. The lowest is at the eighth of the ten: the time that 3 deliveries in 4 beat."""

from visuals import column, line, plot, point, still

PAST = [17, 19, 20, 21, 22, 23, 25, 27, 30, 36]  # minutes, made up, in order
LATE, EARLY = 3, 1  # assumed: a minute later than the list costs three times a minute earlier


def loss(shown):
    """The average over the ten: 3 for each minute a delivery comes after the time shown, 1 for each minute before."""
    return sum(LATE * (y - shown) if y > shown else EARLY * (shown - y) for y in PAST) / len(PAST)


assert sum(PAST) / len(PAST) == 24 and (PAST[4] + PAST[5]) / 2 == 22.5  # the mean, and the median
assert {t: round(loss(t), 1) for t in (22.5, 24, 27, 30)} == {22.5: 9.9, 24: 8.8, 27: 7.8, 30: 8.4}
best = min(range(17, 37), key=loss)
assert best == 27 == PAST[7] and LATE / (LATE + EARLY) == 0.75
assert sum(y > best for y in PAST) == 2  # late on 2 of the 10

still(
    "A late minute costs 3, an early one 1. The mean, 24, gives 8.8; 27, the eighth, 7.8, the lowest.",
    column(
        plot(
            ("time shown (min)", 17, 36),
            ("average loss", 0, 25),
            points=[point(24, loss(24), label="mean"), point(27, loss(27), label="27", mark="now")],
            lines=[line([(t, loss(t)) for t in range(17, 37)], name="loss")],
        ),
        title="Ten deliveries: 17 to 36 min",
    ),
)
