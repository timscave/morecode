"""First and Last Letter: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    ['python'],
    ['at'],
    ['a'],
]

CASES = [
    ["zoo"],
    ["level"],
    ["code"],
    ["zz"],
    ["morecode"],
]


def valid(word) -> bool:
    """The constraints of problem.md."""
    return 1 <= len(word) <= 100 and all("a" <= c <= "z" for c in word)


def large(rng):
    """The longest word."""
    yield ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(100))]


ALTERNATIVE = """
class Solution:
    def first_and_last_letter(self, word):
        return word[:1] + word[len(word) - 1]
"""
