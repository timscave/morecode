"""Add Up a Linked List: the inputs of its cases (scripts/content/build_cases.py)."""

# The statement's examples, as JSON arguments in the signature's order: cases 1 to n.
EXAMPLES = [
    [[4, 1, 5]],
    [[7]],
    [[]],
]

CASES = [
    [[0]],
    [[1, -1]],
    [[-5, -6]],
    [[1, 2, 3, 4, 5, 6]],
    [[10, 10, 10]],
]


def valid(head) -> bool:
    """The constraints of problem.md. A ListNode is a list of its values here."""
    return len(head) <= 1000 and all(-1000 <= x <= 1000 for x in head)


def large(rng):
    """The longest chain."""
    yield [[rng.randint(-1000, 1000) for _ in range(1000)]]


ALTERNATIVE = """
class Solution:
    def add_up_a_linked_list(self, head):
        return head.val + self.add_up_a_linked_list(head.next) if head else 0
"""
