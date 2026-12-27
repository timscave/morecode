"""Islands: the day minus its number stays the same within a streak."""

from visuals import records, step

DAYS = [2, 3, 4, 7, 8]
NUMBERS = list(range(1, len(DAYS) + 1))
islands = [day - number for day, number in zip(DAYS, NUMBERS, strict=True)]
assert islands == [1, 1, 1, 3, 3]


def table(numbered, minus, **marks):
    return records(
        ["day", "number", "day - number"],
        [
            [f"{day} March", NUMBERS[n] if numbered else "", f"{islands[n]} March" if n < minus else ""]
            for n, day in enumerate(DAYS)
        ],
        **marks,
    )


step("The days on which a learner solved something. 5 and 6 March are missing.", table(False, 0, focus="day"))
step("`row_number()` counts them. It does not see the gap.", table(True, 0, focus="number", now=range(5)))
step("From one row to the next, both go up by 1. The difference stays at 1 March.", table(True, 3, focus="day - number", now=range(3)))
step("Over the gap, the day jumps by 3 and the number by 1. The difference is a new one.", table(True, 4, focus="day - number", now=3, done=range(3)))
step("Group by the difference: a streak of 3 days, and one of 2.", table(True, 5, focus="day - number", done=range(3), open=[3, 4]))
