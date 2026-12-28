"""Tidy the Names: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [['  ada ', 'GRACE']],
    [['Linus']],
    [['mARY', ' bo']],
]

CASES = [
    [["a"]],
    [[" b "]],
    [["ALAN", "alan", " Alan "]],
    [["katherine", "  dorothy", "MARGARET  "]],
    [["  gUIDO  "]],
]


def valid(names) -> bool:
    """The constraints of problem.md."""
    return 1 <= len(names) <= 1000 and all(
        1 <= len(name.strip(" ")) <= 20 and name.strip(" ").isascii() and name.strip(" ").isalpha()
        for name in names
    )


def large(rng):
    """The longest list."""
    names = ["".join(rng.choices("abcXYZ", k=rng.randint(1, 20))) for _ in range(1000)]
    yield [[" " * rng.randint(0, 3) + name + " " * rng.randint(0, 3) for name in names]]


ALTERNATIVE = """
class Solution:
    def tidy_the_names(self, names):
        return [name.split()[0].title() for name in names]
"""
