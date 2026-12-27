"""A prompt picked on the test set is no longer tested by it. 20 prompts that are all really right on 85
questions in 100 (assumed, with independent errors, which makes the effect larger than prompts that fail on
the same questions would show), each scored on the 120: the best looks better than any. Exact, no draw."""

from math import comb, sqrt

from visuals import bars, column, records, still

N, P, PROMPTS = 120, 0.85, 20
pmf = [comb(N, k) * P**k * (1 - P) ** (N - k) for k in range(N + 1)]
cdf = [sum(pmf[: k + 1]) for k in range(N + 1)]
best = sum(k * (cdf[k] ** PROMPTS - (cdf[k - 1] if k else 0) ** PROMPTS) for k in range(N + 1))  # E[max of 20]
assert round(best, 1) == 108.9 and round(100 * best / N) == 91


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


whole, aside = wilson(102, 120), wilson(51, 60)
assert [round(100 * x) for x in whole + aside] == [78, 90, 74, 92]

still(
    "20 prompts that are all right 85 times in 100, each scored on the 120: the best looks right 91 times in 100 on them, and 85 on 120 new questions. Assumed.",
    column(
        bars(
            ("Best of 20", 100 * best / N, f"{100 * best / N:.0f}%", None, "bad"),
            ("Same, new 120", 100 * P, "85%", None, "done"),
        ),
        title="Right, in 100",
        note="the best of 20 on the 120 it was picked on",
    ),
    column(
        records(
            ["kept", "questions", "interval"],
            [["picked on", "60", "–"], ["aside", "60", f"{round(100 * aside[0])}% to {round(100 * aside[1])}%"], ["all 120", "120", f"{round(100 * whole[0])}% to {round(100 * whole[1])}%"]],
            focus="interval",
        ),
        title="Keep 60 aside",
        note="at 85% right: 51 of 60, 102 of 120",
    ),
)
