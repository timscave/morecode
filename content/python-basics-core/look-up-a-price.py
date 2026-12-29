"""Look Up a Price: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [['tea', 'cake'], [2, 4], 'cake'],
    [['tea', 'cake'], [2, 4], 'soup'],
    [['juice'], [3], 'juice'],
]

CASES = [
    [["tea"], [2], "cake"],
    [["tea", "cake", "soup"], [2, 4, 6], "tea"],
    [["tea", "cake", "soup"], [5, 5, 5], "soup"],
    [["bread", "bun"], [1, 100], "bun"],
]


def word(text) -> bool:
    return 1 <= len(text) <= 20 and all("a" <= c <= "z" for c in text)


def valid(names, prices, item) -> bool:
    """The constraints of problem.md."""
    return (
        1 <= len(names) == len(prices) <= 1000
        and len(set(names)) == len(names)
        and all(word(text) for text in [*names, item])
        and all(1 <= price <= 100 for price in prices)
    )


def large(rng):
    """The longest menu, with the item last, and with one that is not on it."""
    letters = "abcdefghij"
    names = [a + b + c for a in letters for b in letters for c in letters]
    prices = [rng.randint(1, 100) for _ in names]
    yield [names, prices, names[-1]]
    yield [names, prices, "zzz"]


ALTERNATIVE = """
class Solution:
    def look_up_a_price(self, names, prices, item):
        return prices[names.index(item)] if item in names else -1
"""
