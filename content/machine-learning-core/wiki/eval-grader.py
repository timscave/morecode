"""A model grades the 120 answers, and people check the grader on a random 60. The counts are assumed
(docs/architecture/content.md) and chosen so that the 120 have 102 right answers, as in the lesson on
RAG. Everything that can be worked out is asserted."""

from visuals import records, step

# people (right, wrong) against the model (right, wrong), on the 60 people checked
RR, RW, WR, WW = 49, 2, 4, 5
SAMPLE = RR + RW + WR + WW
people_right, people_wrong = RR + RW, WR + WW
model_right = RR + WR
assert (SAMPLE, people_right, people_wrong, model_right) == (60, 51, 9, 53)
agree = (RR + WW) / SAMPLE
chance = (people_right * model_right + people_wrong * (SAMPLE - model_right)) / SAMPLE**2
kappa = (agree - chance) / (1 - chance)
assert (round(agree, 3), round(chance, 3), round(kappa, 2)) == (0.9, 0.768, 0.57)
# what the grader does to a score on all 120: 102 right and 18 wrong in truth
keeps, lets_through = RR / people_right, WR / people_wrong
marked_right = 102 * keeps + 18 * lets_through
assert (round(100 * keeps), round(100 * lets_through)) == (96, 44)
assert round(marked_right) == 106 and round(100 * 106 / 120, 1) == 88.3 and round(100 * 102 / 120, 1) == 85.0

COLS = ["people", "grader right", "grader wrong"]


def table(shown, now=None, focus=None, bad=None):
    count = {"rr": RR, "rw": RW, "wr": WR, "ww": WW}
    show = lambda box: str(count[box]) if box in shown else "0"  # noqa: E731
    return records(COLS, [["right", show("rr"), show("rw")], ["wrong", show("wr"), show("ww")]], focus=focus, now=now, bad=bad)


step(
    "A model graded all 120 answers: 106 right. People check a random 60 of them, and four boxes count the pairs.",
    table(set()),
)
step(f"People say right and the grader right: {RR} of the {people_right} answers people marked right.", table({"rr"}, now=0, focus="grader right"))
step(f"People right, grader wrong: {RW}. The grader drops {RW} good answers, {100 - round(100 * keeps)}% of them.", table({"rr", "rw"}, now=0, focus="grader wrong"))
step(f"People wrong, grader right: {WR} of the {people_wrong} wrong answers go through, {round(100 * lets_through)}%.", table({"rr", "rw", "wr"}, now=1, focus="grader right"))
step(f"Both wrong: {WW}. They agree on {RR} + {WW} = {RR + WW} of {SAMPLE}: 90%.", table({"rr", "rw", "wr", "ww"}, now=1, focus="grader wrong"))
step(
    f"By chance alone, at 85.0% and 88.3% right, they would agree on {100 * chance:.1f}%. Kappa is {kappa:.2f}.",
    table({"rr", "rw", "wr", "ww"}),
)
step(
    "On all 120: 102 right × 96% + 18 wrong × 44% = 98 + 8 = 106 marked right, 88.3% for a true 85.0%.",
    table({"rr", "rw", "wr", "ww"}, now=1, focus="grader right"),
)
