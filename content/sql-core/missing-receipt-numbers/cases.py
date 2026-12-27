"""Gaps of one number and of many, no gap at all, and numbers that do not start at 1."""

import world

EXAMPLES = [
    {"orders": [[1], [2], [3], [5], [6], [9]]},
    {"orders": [[101], [102], [110]]},
]
CASES = [
    {"orders": []},
    {"orders": [[7]]},
    {"orders": [[i] for i in range(4, 12)]},
    {"orders": [[1], [3], [5], [7]]},
    {"orders": [[1], [100000]]},
]


def generate(rng):
    for count, step in ((8, 2), (15, 3), (30, 4), (80, 2), (200, 6)):
        yield {"orders": [[i] for i in world.ids(rng, count, step)]}
