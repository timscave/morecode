"""A chance of a click is money in the auction: three ads for one place, ranked by bid × chance × 1,000. A chance 20%
too high for cookware changes who wins, what is paid, and how many readers click."""

from visuals import column, records, still

# One place, a second-price auction (assumed): the winner pays, for each click, the least bid that would still win.
BIDS = {"spice box": 0.50, "cookware": 0.80, "knife set": 2.00}  # € a click
REAL = {"spice box": 0.022, "cookware": 0.0125, "knife set": 0.0045}
HIGH = REAL | {"cookware": round(REAL["cookware"] * 1.2, 4)}  # the model 20% too high for one ad


def auction(said):
    worth = {ad: BIDS[ad] * said[ad] * 1000 for ad in BIDS}  # € for 1,000 views, as the model says
    first, second = sorted(worth, key=lambda ad: -worth[ad])[:2]
    paid = worth[second] / (said[first] * 1000)  # € a click
    return worth, first, paid, REAL[first] * 1000 * paid, REAL[first] * 1000  # real € and clicks for 1,000 views


right, wrong = auction(REAL), auction(HIGH)
assert (right[1], round(right[2], 2), round(right[3], 2), right[4]) == ("spice box", 0.45, 10.0, 22.0)
assert (wrong[1], round(wrong[2], 2), round(wrong[3], 2), wrong[4]) == ("cookware", 0.73, 9.17, 12.5)
# A reader's own sums from the printed numbers: 10.00 ÷ 22 = €0.45; 11.00 ÷ 15 = €0.73; 12.5 × €0.733 = €9.17.
# Had all three been 20% too high, the order and the price of a click would be the same: both sides grow by 1.2.
everyone = auction({ad: p * 1.2 for ad, p in REAL.items()})
assert everyone[1] == right[1] and round(everyone[2], 4) == round(right[2], 4)


def table(said, worth):
    return [[ad, f"€{BIDS[ad]:.2f}", f"{100 * said[ad]:g}", f"€{worth[ad]:.2f}"] for ad in BIDS]


still(
    "Real: spice box wins at €0.45 a click. Cookware 20% too high: it wins at €0.73, €9.17 a 1,000.",
    column(
        records(["ad", "bid", "in 100", "€/1,000"], table(REAL, right[0]), now=0, focus="€/1,000"),
        title="Real chances: 22 clicks, €10.00",
    ),
    column(
        records(["ad", "bid", "in 100", "€/1,000"], table(HIGH, wrong[0]), now=1, focus="€/1,000"),
        title="One too high: 12.5 clicks, €9.17",
    ),
)
