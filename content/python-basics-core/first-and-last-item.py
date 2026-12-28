"""First and Last Item: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [[4, 8, 15, 16]],
    [[7, 3]],
    [[5]],
]

CASES = [
    [[0, 0]],
    [[-1, 5, -9]],
    [[1, 2, 3, 4, 5]],
    [[9, 1, 1, 1]],
]


def valid(nums) -> bool:
    """The constraints of problem.md."""
    return 1 <= len(nums) <= 1000 and all(-1000 <= x <= 1000 for x in nums)


def large(rng):
    """The longest list."""
    yield [[rng.randint(-1000, 1000) for _ in range(1000)]]


ALTERNATIVE = """
class Solution:
    def first_and_last_item(self, nums):
        return nums[:1] + nums[len(nums) - 1:]
"""
