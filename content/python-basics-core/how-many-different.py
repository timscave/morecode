"""How Many Different: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [[4, 1, 4, 4]],
    [[3, 6, 9]],
    [[]],
]

CASES = [
    [[7]],
    [[2, 2, 2]],
    [[1, 2, 1, 2, 3]],
    [[-1, 1]],
    [[0, 0, 5]],
]


def valid(nums) -> bool:
    """The constraints of problem.md."""
    return len(nums) <= 1000 and all(-1000 <= x <= 1000 for x in nums)


def large(rng):
    """The longest list, with many repeats and with none."""
    yield [[rng.randint(-50, 50) for _ in range(1000)]]
    yield [rng.sample(range(-1000, 1001), 1000)]


ALTERNATIVE = """
class Solution:
    def how_many_different(self, nums):
        seen = []
        for x in nums:
            if x not in seen:
                seen.append(x)
        return len(seen)
"""
