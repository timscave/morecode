"""Sum of Squares: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [[1, 2, 3]],
    [[-2, 5]],
    [[]],
]

CASES = [
    [[0]],
    [[10]],
    [[-3, -4]],
    [[1, 1, 1, 1]],
    [[2, 4, 6, 8]],
]


def valid(nums) -> bool:
    """The constraints of problem.md."""
    return len(nums) <= 1000 and all(-1000 <= x <= 1000 for x in nums)


def large(rng):
    """The longest list."""
    yield [[rng.randint(-1000, 1000) for _ in range(1000)]]


ALTERNATIVE = """
class Solution:
    def sum_of_squares(self, nums):
        return sum(abs(x) ** 2 for x in nums)
"""
