"""What a long run costs: the model reads the whole text every turn, so the tokens read grow
faster than the turns. With the earlier text cached, only what is new is read at full price. Assumed: 2,000
tokens to start, 500 added by each turn, and every earlier token at a tenth of the price."""

from visuals import bars, column, still

START, ADDED, CACHED = 2_000, 500, 0.1


def read(n):
    """Tokens read in n turns, all of them at full price."""
    return sum(START + ADDED * t for t in range(n))


def fresh(n):
    """Tokens that are new to the model: the start, and what each turn adds."""
    return START + ADDED * (n - 1)


def priced(n):
    """With a cached start: new tokens at full price, the others at a tenth."""
    return fresh(n) + CACHED * (read(n) - fresh(n))


assert read(n=5) == 15_000 and read(10) == 42_500 and read(20) == 135_000
assert read(20) == START * 20 + ADDED * 20 * 19 // 2
assert round(read(20) / read(10), 1) == 3.2  # twice the turns, a bit over three times the tokens
assert fresh(10) == 6_500 and round(priced(10)) == 10_100
assert round(priced(10) / read(10), 2) == 0.24
assert round(priced(5)) == 5_100 and round(priced(20)) == 23_850

still(
    "Assumed: 2,000 tokens to start, 500 added a turn. From 10 turns to 20, reading grows 3.2 times.",
    column(
        bars(
            ("5 turns", read(5), f"{read(5):,}"),
            ("10 turns", read(10), f"{read(10):,}"),
            ("20 turns", read(20), f"{read(20):,}", None, "now"),
        ),
        title="Tokens read",
        note="its own scale",
    ),
    column(
        bars(
            ("no cache", read(10), f"{read(10):,}"),
            ("earlier text cached", priced(10), f"{round(priced(10)):,}", None, "now"),
        ),
        title="10 turns, priced",
        note="its own scale; earlier tokens count a tenth",
    ),
)
