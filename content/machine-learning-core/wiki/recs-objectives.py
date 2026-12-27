"""Three videos for Dalia's home page, ranked by what each predicted outcome rewards: the chance of a click rewards the
title, the minutes reward the long video, and a score that takes regret away picks the third."""

from visuals import column, records, still

# Made-up predictions for one showing: the chance of a click, the minutes watched (0 without a click), and the chance
# that she would answer "no" to "worth your time?".
VIDEOS = {
    "10 hacks": (0.30, 0.30 * 3, 0.30 * 0.40),  # a title that promises much: 3 minutes, and 4 in 10 regret it
    "cup final": (0.06, 0.06 * 80, 0.06 * 0.10),  # a whole match: 80 minutes
    "sourdough": (0.18, 0.18 * 11, 0.18 * 0.02),
}
WEIGHTS = (1, 0.03, 2)  # a product decision, tried in an A/B test, not learned


def score(click, minutes, regret):
    return WEIGHTS[0] * click + WEIGHTS[1] * minutes - WEIGHTS[2] * regret


ROWS = {name: (f"{c:.2f}", f"{m:.1f}", f"{r:.3f}", f"{score(c, m, r):.2f}") for name, (c, m, r) in VIDEOS.items()}
assert ROWS == {
    "10 hacks": ("0.30", "0.9", "0.120", "0.09"),
    "cup final": ("0.06", "4.8", "0.006", "0.19"),
    "sourdough": ("0.18", "2.0", "0.004", "0.23"),
}
first = {i: max(VIDEOS, key=lambda v: VIDEOS[v][i]) for i in range(2)}
assert first == {0: "10 hacks", 1: "cup final"} and max(VIDEOS, key=lambda v: score(*VIDEOS[v])) == "sourdough"
# A reader's own sum from the printed numbers gives the printed score: 0.18 + 0.03 × 2.0 − 2 × 0.004 = 0.232.
assert all(f"{float(c) + 0.03 * float(m) - 2 * float(r):.2f}" == s for c, m, r, s in ROWS.values())

still(
    "Clicks pick 10 hacks, minutes the cup final; click + 0.03 × minutes − 2 × regret, sourdough.",
    column(
        records(["video", "click", "min"], [[name, *ROWS[name][:2]] for name in ROWS], now=2),
        title="Predicted for one showing",
    ),
    column(
        records(["video", "regret", "score"], [[name, *ROWS[name][2:]] for name in ROWS], now=2, focus="score"),
        title="Regret, and the score",
    ),
)
