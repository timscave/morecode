"""Limits on a run: turns, tokens (money) and time, counted by the program and not by the model.
A run that repeats one failing search is stopped by the cap on tokens before the cap on turns.
The caps and the sizes are assumptions, those of the loop: 2,000 tokens to start, 500 a turn."""

from visuals import column, records, still

START, ADDED = 2_000, 500
TURNS, TOKENS, SECONDS = 12, 40_000, 60


def read(n):
    return sum(START + ADDED * t for t in range(n))


# The program checks before each turn: would this turn take the tokens read over the cap?
stopped = max(n for n in range(1, TURNS + 1) if read(n) <= TOKENS)
assert stopped == 9 and read(9) == 36_000 and read(10) == 42_500 and read(12) == 57_000

still(
    "Assumed caps. A run that repeats one failing search is stopped by the tokens after 9 turns, not the 12.",
    column(
        records(["cap", "set at"], [["turns", "12"], ["tokens read", "40,000"], ["time", "60 seconds"]], focus="set at"),
        records(
            ["says", "what"],
            [["done", "job, bulletin 31"], ["not done", "part not ordered"], ["next", "ask again, or order it"]],
            focus="what",
        ),
        title="Caps, and what the user gets",
        note="counted by the program",
    ),
    column(
        records(
            ["turn", "tokens read in all"],
            [["9", "36,000"], ["10", "42,500"], ["12", "57,000"]],
            focus="tokens read in all",
            now=0,
            bad=[1, 2],
        ),
        title="A stuck run",
        note="turns 10 and 12 never start",
    ),
)
