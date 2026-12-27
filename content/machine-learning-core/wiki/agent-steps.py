"""Ten steps that are each right 95% of the time. The chance that all ten are right is 0.95^10
only if the steps are independent and no wrong step is put right. A check that catches some of the
wrong results, followed by one retry, changes that. All the rates are assumptions."""

from visuals import bars, column, records, still

P = 0.95  # a step, or a retry, is right with this chance
CAUGHT = 0.8  # the check catches this share of wrong results, and flags no right one
STEPS = 10

alone = P**STEPS
# A step is right at the first try, or wrong, caught, and right at the retry (which is not checked).
with_check = P + (1 - P) * CAUGHT * P
checked = with_check**STEPS
# What each step must be for ten steps to be right 95% of the time.
needed = 0.95 ** (1 / STEPS)

assert round(alone, 3) == 0.599
assert round(with_check, 4) == 0.988
assert round(checked, 3) == 0.886
assert round(needed, 4) == 0.9949 and round(0.995**STEPS, 3) == 0.951
# The cost: a call for the step, a call for its check, and a retry when the check says so.
calls = STEPS * 2 + STEPS * (1 - P) * CAUGHT
assert round(calls, 1) == 20.4  # against 10 calls without a check

still(
    "Assumed: steps are independent, each right 95% of the time, and a wrong one is never put right: 60%.",
    column(
        bars(
            ("1 step", P, f"{P:.0%}"),
            ("10 steps", alone, f"{alone:.0%}", None, "now"),
            ("10, check + retry", checked, f"{checked:.0%}"),
            ("10 at 99.5% each", 0.995**STEPS, f"{0.995**STEPS:.0%}"),
        ),
        title="Chance that every step is right",
    ),
    column(
        records(
            ["assumed", "value"],
            [["a step is right", "95%"], ["a wrong one caught", "80%"], ["a right one flagged", "0%"], ["the retry is right", "95%"]],
            focus="value",
        ),
        title="For the check and retry",
        note="about 20 calls instead of 10",
    ),
)
