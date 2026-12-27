"""Voters that are each right 60% of the time and err independently are right together much more often
as there are more of them. Voters that make the same mistakes gain nothing; and voters right less than
half the time get worse. Worked out exactly."""

from math import comb

from visuals import line, plot, point, step

AXES = ("voters", 0, 101), ("majority is right", 0, 1)
ODD = range(1, 102, 2)


def majority(n, right):
    """The chance that more than half of n independent voters, each right with this chance, are right."""
    return sum(comb(n, k) * right**k * (1 - right) ** (n - k) for k in range(n // 2 + 1, n + 1))


assert round(majority(1, 0.6), 9) == 0.6
assert round(majority(3, 0.6), 3) == 0.648  # 0.6³ + 3 × 0.6² × 0.4
assert round(majority(11, 0.6), 3) == 0.753
assert round(majority(31, 0.6), 3) == 0.872 and round(majority(101, 0.6), 3) == 0.979
assert round(majority(101, 0.45), 3) == 0.156 and round(majority(101, 0.5), 9) == 0.5

LINES = [
    line([(n, majority(n, 0.6)) for n in ODD], name="60% each"),
    line([(n, majority(n, 0.45)) for n in ODD], name="45% each"),
    line([(1, 0.6), (101, 0.6)], name="same errors"),
]


def picture(n, chance, mark="now", also=None):
    spots = [point(n, chance, mark=mark)] + ([point(*also, mark=mark)] if also else [])
    return plot(*AXES, points=spots, lines=LINES)


step("One voter, right 60% of the time: right with chance 0.6.", picture(1, 0.6))
step("Three voters who err independently, majority of 2: right with 0.648.", picture(3, majority(3, 0.6)))
step("Eleven voters: 0.753. Thirty-one: 0.872. Both marked.", picture(11, majority(11, 0.6), also=(31, majority(31, 0.6))))
step("101 voters: 0.979. Each is no better than before; the vote is.", picture(101, majority(101, 0.6), "done"))
step("The same 101, each right only 45% of the time: together right with only 0.156.", picture(101, majority(101, 0.45), "bad"))
step("Voters that make the same mistakes: 101 of them are right 0.6, as one is.", picture(101, 0.6, "bad"))
