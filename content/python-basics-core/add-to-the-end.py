"""Add to the End: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [['bread', 'milk'], 'eggs'],
    [[], 'tea'],
    [['tea'], 'tea'],
]

CASES = [
    [["a", "b", "c"], "d"],
    [["rice"], "beans"],
    [["x", "x"], "y"],
    [["salt", "pepper", "oil", "flour"], "sugar"],
]


def word(text) -> bool:
    return 1 <= len(text) <= 20 and all("a" <= c <= "z" for c in text)


def valid(items, item) -> bool:
    """The constraints of problem.md."""
    return len(items) <= 1000 and all(word(text) for text in [*items, item])


def large(rng):
    """The longest list."""
    yield [["".join(rng.choices("abcdefgh", k=5)) for _ in range(1000)], "last"]


ALTERNATIVE = """
class Solution:
    def add_to_the_end(self, items, item):
        return [*items, item]
"""
