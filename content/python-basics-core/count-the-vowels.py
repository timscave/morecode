"""Count the Vowels: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    ['banana'],
    ['queue'],
    ['rhythm'],
]

CASES = [
    ["a"],
    ["b"],
    ["aeiou"],
    ["python"],
    ["eee"],
    ["programming"],
]


def valid(word) -> bool:
    """The constraints of problem.md."""
    return 1 <= len(word) <= 1000 and all("a" <= c <= "z" for c in word)


def large(rng):
    """The longest word."""
    yield ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(1000))]


ALTERNATIVE = """
class Solution:
    def count_the_vowels(self, word):
        return sum(word.count(vowel) for vowel in "aeiou")
"""
