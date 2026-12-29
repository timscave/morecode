"""FizzBuzz: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [5],
    [1],
    [15],
]

CASES = [
    [2],
    [3],
    [10],
    [16],
    [30],
    [100],
]


def valid(n) -> bool:
    """The constraints of problem.md."""
    return 1 <= n <= 1000


def large(rng):
    """The longest list."""
    yield [1000]


ALTERNATIVE = """
class Solution:
    def fizzbuzz(self, n):
        return ["Fizz" * (i % 3 == 0) + "Buzz" * (i % 5 == 0) or str(i) for i in range(1, n + 1)]
"""
