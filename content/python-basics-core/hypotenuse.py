"""Hypotenuse: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [3, 4],
    [1, 1],
    [5, 12],
]

CASES = [
    [8, 15],
    [1, 2],
    [10, 10],
    [6, 8],
    [1, 1000],
]


def valid(a, b) -> bool:
    """The constraints of problem.md."""
    return 1 <= a <= 1000 and 1 <= b <= 1000


def large(rng):
    """The longest sides."""
    yield [1000, 1000]
    yield [rng.randint(500, 1000), rng.randint(500, 1000)]


ALTERNATIVE = """
class Solution:
    def hypotenuse(self, a, b):
        return abs(complex(a, b))
"""
