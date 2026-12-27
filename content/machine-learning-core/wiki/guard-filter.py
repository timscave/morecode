"""What a filter catches, with assumed rates, and what many tries do to it. Assumed: 10 of
Tidewell's 6,000 questions a day reach a text with an attack; the filter catches 99 attacks in 100
and stops 1 real question in 100; an attacker's tries are independent."""

from visuals import column, records, still

QUESTIONS, ATTACKS = 6_000, 10
CATCH, ALARM = 0.99, 0.01
real = QUESTIONS - ATTACKS
caught, passed = ATTACKS * CATCH, ATTACKS * (1 - CATCH)
stopped_real = real * ALARM
assert real == 5_990 and round(caught, 1) == 9.9 and round(passed, 1) == 0.1
assert round(stopped_real, 1) == 59.9 and round(real - stopped_real, 1) == 5_930.1
stopped = caught + stopped_real
assert round(stopped, 1) == 69.8
attack_share = caught / stopped
assert round(attack_share, 2) == 0.14 and round(1 - attack_share, 2) == 0.86
assert round(passed * 365, 1) == 36.5  # attacks through in a year


def through(n):
    """Chance that at least one of n independent tries gets past a filter that catches CATCH."""
    return 1 - CATCH**n


TRIES = [1, 10, 69, 100, 459]
shown = [f"{through(n):.1%}" if n == 10 else f"{through(n):.0%}" for n in TRIES]
assert shown == ["1%", "9.6%", "50%", "63%", "99%"]

still(
    "Assumed: the filter catches 99 attacks in 100 and stops 1 real question in 100. Few of those stopped are attacks.",
    column(
        records(
            ["a day", "attacks", "real"],
            [["asked", "10", "5,990"], ["stopped", "9.9", "59.9"], ["through", "0.1", "5,930.1"]],
            focus="attacks",
        ),
        records(["of 69.8 stopped", "share"], [["attacks", "14%"], ["real questions", "86%"]], focus="share", now=1),
        title="One day, 6,000 questions",
    ),
    column(
        records(["tries", "one gets through"], [[n, text] for n, text in zip(TRIES, shown)], focus="one gets through"),
        title="One attacker, many tries",
        note="independent tries, assumed",
    ),
)
