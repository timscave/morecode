"""Last Digit: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [347],
    [90],
    [5],
]

CASES = [
    [0],
    [10],
    [19],
    [100],
    [2024],
    [99999],
]


def valid(n) -> bool:
    """The constraints of problem.md."""
    return 0 <= n <= 10**9


def large(rng):
    """The largest numbers."""
    yield [10**9]
    yield [rng.randint(10**8, 10**9)]


ALTERNATIVE = """
class Solution:
    def last_digit(self, n):
        return int(str(n)[-1])
"""
