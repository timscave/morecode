"""Even or Odd: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [8],
    [13],
    [0],
]

CASES = [
    [1],
    [2],
    [-3],
    [-10],
    [999],
]


def valid(n) -> bool:
    """The constraints of problem.md."""
    return -(10**6) <= n <= 10**6


def large(rng):
    """The two ends."""
    yield [10**6]
    yield [-(10**6) + 1]


ALTERNATIVE = """
class Solution:
    def even_or_odd(self, n):
        return ["even", "odd"][n & 1]
"""
