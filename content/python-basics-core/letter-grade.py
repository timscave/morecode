"""Letter Grade: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [94],
    [80],
    [69],
]

CASES = [
    [100],
    [90],
    [89],
    [79],
    [70],
    [35],
    [0],
]


def valid(score) -> bool:
    """The constraints of problem.md."""
    return 0 <= score <= 100


def large(rng):
    """Two scores more: there is nothing larger."""
    yield [85]
    yield [75]


ALTERNATIVE = """
class Solution:
    def letter_grade(self, score):
        return "FFFFFFFCBAA"[score // 10]
"""
