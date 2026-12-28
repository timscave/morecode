"""Rectangle Area: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [3, 4],
    [7, 7],
    [1, 250],
]

CASES = [
    [1, 1],
    [2, 9],
    [9, 2],
    [15, 10],
    [123, 45],
]


def valid(width, height) -> bool:
    """The constraints of problem.md."""
    return 1 <= width <= 10000 and 1 <= height <= 10000


def large(rng):
    """The largest sides."""
    yield [10000, 10000]
    yield [rng.randint(5000, 10000), rng.randint(5000, 10000)]


ALTERNATIVE = """
class Solution:
    def rectangle_area(self, width, height):
        return sum([width] * height)
"""
