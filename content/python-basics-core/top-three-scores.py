"""Top Three Scores: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [[50, 90, 70, 80]],
    [[10, 30, 30, 20]],
    [[1, 2, 3]],
]

CASES = [
    [[0, 0, 0]],
    [[100, 0, 50, 100, 100]],
    [[5, 4, 3, 2, 1]],
    [[42, 7, 99, 13, 68, 21]],
]


def valid(scores) -> bool:
    """The constraints of problem.md."""
    return 3 <= len(scores) <= 1000 and all(0 <= x <= 100 for x in scores)


def large(rng):
    """The longest list."""
    yield [[rng.randint(0, 100) for _ in range(1000)]]


ALTERNATIVE = """
import heapq


class Solution:
    def top_three_scores(self, scores):
        return heapq.nlargest(3, scores)
"""
