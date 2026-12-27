"""The first version of Kettlebay's assistant on 300 test conversations whose right outcome the support leads wrote:
an answer from a help page or an order, or a hand-over. The results are assumed."""

from visuals import column, records, still

ANSWER_KEY, HAND_KEY = 220, 80  # the right outcome: an answer, or a hand-over
RIGHT, WRONG_A, NEEDLESS = 192, 12, 16  # of the 220
HANDED, WRONG_H = 74, 6  # of the 80: handed over, or answered when it should not have
assert RIGHT + WRONG_A + NEEDLESS == ANSWER_KEY and HANDED + WRONG_H == HAND_KEY

# Assumed costs: 8.58 cents of tokens a conversation (support-costs.py), €4 for a person, €10 for a wrong answer.
TOKENS, PERSON, WRONG = 0.0858, 4, 10
tests = ANSWER_KEY + HAND_KEY
wrong, handed = WRONG_A + WRONG_H, NEEDLESS + HANDED
cost = tests * TOKENS + handed * PERSON + wrong * WRONG
assert (wrong, handed, round(cost), round(cost / tests, 2)) == (18, 90, 566, 1.89)
assert (tests * PERSON, round(100 * RIGHT / ANSWER_KEY)) == (1_200, 87)

still(
    "Assumed: of 300 test chats, 192 answered right, 18 wrong, 90 handed over: €566, €1.89 a chat.",
    column(
        records(
            ["300 test chats", "count"],
            [
                ["answered, right", RIGHT],
                ["answered, wrong", f"{WRONG_A} + {WRONG_H}"],
                ["handed over, right", HANDED],
                ["handed over, not needed", NEEDLESS],
                ["cost", f"€{round(cost)}"],
            ],
            now=1,
        ),
        title="The first version",
        note="12 wrong answers, and 6 answers where a person was due.",
    ),
)
