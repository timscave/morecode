"""Reverse the Words: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    ['one two three'],
    ['hello'],
    ['I am here'],
]

CASES = [
    ["a b"],
    ["the sky is blue"],
    ["to be or not to be"],
    ["Python is fun"],
]


def valid(sentence) -> bool:
    """The constraints of problem.md."""
    words = sentence.split(" ")
    return len(sentence) <= 1000 and len(words) <= 200 and all(w.isascii() and w.isalpha() for w in words)


def large(rng):
    """The most words."""
    yield [" ".join("".join(rng.choices("abcdef", k=4)) for _ in range(200))]


ALTERNATIVE = """
class Solution:
    def reverse_the_words(self, sentence):
        result = ""
        for word in sentence.split(" "):
            result = word + (" " + result if result else "")
        return result
"""
