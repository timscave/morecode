"""Cranklet's 1,000 days of sales cut into training, validation and test sets, each with what it is for."""

from visuals import bars, step

SALES_A_DAY, DAYS = 6_000, 1_000
FIRST, SECOND = 800, 100  # days to train on, then days to choose on; the last 100 days are the test
SETS = [("training", 1, FIRST), ("validation", FIRST + 1, FIRST + SECOND), ("test", FIRST + SECOND + 1, DAYS)]
sales = [(last - first + 1) * SALES_A_DAY for _, first, last in SETS]
assert sales == [4_800_000, 600_000, 600_000] and sum(sales) == 6_000_000  # all the sold bikes Cranklet keeps


def picture(now=None):
    return bars(*[(name, n, f"{n:,}", None, "now" if name == now else None) for (name, _, _), n in zip(SETS, sales)])


step("Cranklet keeps 6 million sold bikes: 1,000 days of 6,000 sales. They are cut by day into three sets.", picture())
step("The **training set**, days 1 to 800: the weights are fitted to it, and it is looked at at every step.", picture("training"))
step("The **validation set**, days 801 to 900: it chooses between models and settings, and is looked at once for each choice.", picture("validation"))
step("The **test set**, days 901 to 1,000: it says how good the chosen model is, once, at the end.", picture("test"))
