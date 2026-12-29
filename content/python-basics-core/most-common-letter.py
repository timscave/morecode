"""Most Common Letter: the inputs of its cases (scripts/content/build_cases.py)."""

from collections import Counter

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    ['banana'],
    ['zoo'],
    ['x'],
]

CASES = [
    ["aab"],
    ["abb"],
    ["levell"],
    ["mississippis"],
    ["zzzyyx"],
    ["abcabca"],
]


def valid(word) -> bool:
    """The constraints of problem.md."""
    top = Counter(word).most_common(2)
    return (
        1 <= len(word) <= 1000
        and all("a" <= c <= "z" for c in word)
        and (len(top) == 1 or top[0][1] > top[1][1])
    )


def large(rng):
    """The longest word, where `q` leads."""
    letters = list("q" * 100 + "".join(rng.choice("abcdefghijklmnoprstuvwxyz") for _ in range(900)))
    rng.shuffle(letters)
    yield ["".join(letters)]


ALTERNATIVE = """
class Solution:
    def most_common_letter(self, word):
        return max(word, key=word.count)
"""
