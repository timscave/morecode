"""A baseline first: always guess the average, or always guess the most common answer."""

from visuals import bars, column, still

AGES = [1, 2, 2, 3, 4, 5, 6, 7, 9, 11]  # years, x
PRICES = [570, 530, 475, 570, 515, 405, 430, 325, 215, 115]  # euros they sold for, y
N = len(AGES)
AVERAGE = sum(PRICES) / N
mae_average = sum(abs(AVERAGE - y) for y in PRICES) / N
mae_line = sum(abs(-45 * x + 640 - y) for x, y in zip(AGES, PRICES)) / N
assert (AVERAGE, mae_average, mae_line) == (415, 120, 36)

LISTINGS, SCAMS = 20_000, 100
right = (LISTINGS - SCAMS) / LISTINGS  # always "not a scam"
assert right == 0.995 and SCAMS / LISTINGS == 1 / 200

still(
    "Two guesses that need no learning. The average price is off by €120 on the ten bikes; always saying `not a scam` is right 99.5% of the time and finds none.",
    column(
        bars(("always €415", mae_average, "off by €120"), ("the line", mae_line, "off by €36", None, "now")),
        title="Price: a typical miss",
        note="on the ten bikes the line was fitted to",
    ),
    column(
        bars(("`not a scam`", right * 100, "99.5% right"), ("scams found", 0, "0 of 100", None, "bad")),
        title="Scam check: 20,000 listings",
        note="a day, 1 in 200 a scam",
    ),
)
