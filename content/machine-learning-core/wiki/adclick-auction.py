"""A chance of a click is money in the auction: three ads for one place, ranked by bid × chance × 1,000. Which chance
is 20% too high decides what it costs: cookware's changes the winner, the winner's lowers the price, all three nothing."""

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
# Only the chances' sizes against each other count here. The winner 20% too high still wins, and pays less a click:
# €10.00 ÷ 26.4 = €0.379, so 22 real clicks bring €8.33.
winner = auction(REAL | {"spice box": REAL["spice box"] * 1.2})
assert (winner[1], round(winner[2], 3), round(winner[3], 2)) == ("spice box", 0.379, 8.33)


CASES = [("none", right), ("cookware", wrong), ("spice box", winner), ("all three", everyone)]
ADS = [[ad, f"€{BIDS[ad]:.2f}", f"{100 * REAL[ad]:g}", f"€{right[0][ad]:.2f}"] for ad in BIDS]
assert [round(case[3], 2) for _, case in CASES] == [10.0, 9.17, 8.33, 10.0]

still(
    "Spice box wins at €0.45 a click. Which ad is 20% too high decides: €9.17, €8.33 or no change.",
    column(
        records(["ad", "bid", "in 100", "€/1,000"], ADS, now=0, focus="€/1,000"),
        records(["20% high", "wins", "earns"], [[name, case[1], f"€{case[3]:.2f}"] for name, case in CASES], now=1, focus="earns"),
        title="Three ads for one place",
        note="Earns: € for 1,000 views",
    ),
)
