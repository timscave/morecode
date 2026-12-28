"""How Many Halvings: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [8],
    [10],
    [1],
]

CASES = [
    [2],
    [3],
    [4],
    [7],
    [100],
    [1023],
    [1024],
]


def valid(n) -> bool:
    """The constraints of problem.md."""
    return 1 <= n <= 10**9


def large(rng):
    """The largest number, and a power of 2 with its neighbour."""
    yield [10**9]
    yield [2**29]
    yield [2**29 - 1]


ALTERNATIVE = """
class Solution:
    def how_many_halvings(self, n):
        return n.bit_length() - 1
"""
