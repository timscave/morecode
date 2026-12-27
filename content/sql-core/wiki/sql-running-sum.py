"""A running total, one movement at a time."""

from visuals import records, step

MOVES = [("1 March", 20.0), ("2 March", -6.9), ("6 March", -5.0), ("7 March", 10.0)]
COLS = ["moved_at", "amount", "balance"]
balances, total = [], 0
for _, amount in MOVES:
    total += amount
    balances.append(round(total, 2))
assert balances == [20, 13.1, 8.1, 18.1]


def rows(known):
    return [[day, f"{a:+.2f}", f"{balances[n]:.2f}" if n < known else ""] for n, (day, a) in enumerate(MOVES)]


SAY = [
    "The first movement: 20.00 is put on the card. The sum so far is 20.00.",
    "The window grows by one row. It holds +20.00 and −6.90: 13.10.",
    "It still starts at the first row. The last movement counts, and all before it: 8.10.",
    "At the last row the window holds everything, so this is what is on the card: 18.10.",
]
for n, say in enumerate(SAY):
    step(say, records(COLS, rows(n + 1), focus="amount", now=n, open=range(n)))
