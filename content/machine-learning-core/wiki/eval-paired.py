"""A new prompt fixes 10 answers and breaks 4, on the 120 questions: the exact two-sided p of the paired
test, and what would settle it. Each changed answer is, if the prompts are equally good, a fair coin."""

from math import comb

from visuals import column, plot, point, records, still

OLD_RIGHT, NEW_RIGHT, TOTAL = 102, 108, 120
FIXED, BROKEN = 10, 4
BOTH_RIGHT = OLD_RIGHT - BROKEN
BOTH_WRONG = TOTAL - OLD_RIGHT - FIXED
assert (BOTH_RIGHT, BOTH_WRONG) == (98, 8) and BOTH_RIGHT + FIXED == NEW_RIGHT
assert BOTH_RIGHT + BROKEN + FIXED + BOTH_WRONG == TOTAL


def p_two_sided(a, b):
    """Exact two-sided p: twice the chance of a split at least as lopsided as a against b out of a + b fair tosses."""
    n = a + b
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(a, b) + 1)) / 2**n)


CHANGED = FIXED + BROKEN
p = p_two_sided(FIXED, BROKEN)
assert CHANGED == 14 and round(p, 3) == 0.18 and sum(comb(14, i) for i in range(5)) == 1471
chance = [100 * comb(CHANGED, k) / 2**CHANGED for k in range(CHANGED + 1)]
assert round(sum(chance[:5]), 2) == 8.98  # one tail, 1471 / 16384
# the smallest number fixed that settles it with 4 broken, and the same 5 : 2 split twice and more
need = next(f for f in range(BROKEN, 40) if p_two_sided(f, BROKEN) < 0.05)
assert need == 13 and round(p_two_sided(13, 4), 3) == 0.049
assert round(p_two_sided(20, 8), 3) == 0.036 and round(p_two_sided(15, 6), 3) == 0.078
assert round(100 * 28 / 120) == 23  # 14 changed of 120 is 11.7%: 28 changed needs about 240 questions
assert 28 / (CHANGED / TOTAL) == 240

counted = {k for k in range(CHANGED + 1) if k >= FIXED or k <= BROKEN}
rows = [
    [str(FIXED), str(BROKEN), f"{p:.2f}"],
    [str(need), str(BROKEN), f"{p_two_sided(need, BROKEN):.3f}"],
    ["20", "8", f"{p_two_sided(20, 8):.3f}"],
]

still(
    "10 fixed and 4 broken of 120: if the prompts were equal, a split this lopsided either way comes up 18 times in 100. 13 against 4, or 20 against 8, would settle it.",
    column(
        records(
            ["old prompt", "new right", "new wrong"],
            [["right", str(BOTH_RIGHT), str(BROKEN)], ["wrong", str(FIXED), str(BOTH_WRONG)]],
            focus="new right",
            now=1,
        ),
        title="The 120 answers, in pairs",
    ),
    column(
        plot(
            ("fixes of the 14", 0, 14),
            ("chance (%)", 0, 25),
            points=[point(k, round(chance[k], 1), "counted" if k in counted else "not", mark="now" if k == FIXED else None) for k in range(CHANGED + 1)],
            groups=("counted", "not"),
        ),
        records(["fixed", "broken", "p"], rows, focus="p"),
        title="If the prompts were equal",
        note="circles: the tails that p counts",
    ),
)
