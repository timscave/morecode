"""Leap Year: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [2024],
    [1900],
    [2000],
]

CASES = [
    [2023],
    [2100],
    [1996],
    [2400],
    [4],
    [1],
    [2026],
    [200],
]


def valid(year) -> bool:
    """The constraints of problem.md."""
    return 1 <= year <= 9999


def large(rng):
    """The last years there are."""
    yield [9999]
    yield [9996]
    yield [9900]


ALTERNATIVE = """
import calendar


class Solution:
    def leap_year(self, year):
        return calendar.isleap(year)
"""
