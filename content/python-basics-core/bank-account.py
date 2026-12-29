"""Bank Account: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [10, [['deposit', 5], ['withdraw', 12]]],
    [20, [['withdraw', 50], ['withdraw', 20]]],
    [0, [['deposit', 1], ['deposit', 1]]],
]

CASES = [
    [5, [["withdraw", 5]]],
    [5, [["withdraw", 6]]],
    [0, [["withdraw", 1], ["deposit", 3], ["withdraw", 1]]],
    [100, [["deposit", 50], ["withdraw", 150], ["withdraw", 1], ["deposit", 7]]],
    [1000, [["deposit", 1000], ["deposit", 1000]]],
]


def valid(balance, calls) -> bool:
    """The constraints of problem.md."""
    return (
        0 <= balance <= 1000
        and 1 <= len(calls) <= 100
        and all(name in ("deposit", "withdraw") and 1 <= amount <= 1000 for name, amount in calls)
    )


def large(rng):
    """The most calls."""
    for _ in range(2):
        yield [
            rng.randint(0, 1000),
            [[rng.choice(["deposit", "withdraw"]), rng.randint(1, 1000)] for _ in range(100)],
        ]


ALTERNATIVE = """
class BankAccount:
    def __init__(self, balance):
        self.moves = [balance]

    def deposit(self, amount):
        self.moves.append(amount)
        return sum(self.moves)

    def withdraw(self, amount):
        if sum(self.moves) - amount >= 0:
            self.moves.append(-amount)
        return sum(self.moves)
"""
