"""Greeting: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    ['Ada'],
    ['Mary Ann'],
]

CASES = [
    ["Linus"],
    ["grace"],
    ["X"],
    ["name"],
    ["Jean Luc"],
]


def valid(name) -> bool:
    """The constraints of problem.md."""
    return 1 <= len(name) <= 50 and all(c == " " or "a" <= c.lower() <= "z" for c in name)


def large(rng):
    """The longest name."""
    yield ["".join(rng.choice("abcdefghij") for _ in range(50))]


ALTERNATIVE = """
class Solution:
    def greeting(self, name):
        return "Hello, " + name + "!"
"""
