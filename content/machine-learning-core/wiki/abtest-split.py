"""An A/B test of the search ranking: renters split at random, and the gap in booking rate with
its 95% interval, which narrows as renters come in."""

import math
import random

from visuals import line, plot, point, step

# Assumed: the share of searching renters who book, by group and slice. Overall A is 10.0%, B 10.5%.
RATES = {"A": {"returning": 0.110, "new": 0.060}, "B": {"returning": 0.118, "new": 0.053}}
NEW = 0.2  # 1 renter in 5 has never rented
RENTERS, LOOK = 500_000, 20_000  # a week of searching renters, and a look every 20,000


def run(seed):
    """Each renter falls in A or B by a coin toss, books or not, and is counted."""
    rng = random.Random(seed)
    counts = {(g, s): [0, 0] for g in "AB" for s in ("returning", "new")}
    looks = []
    for i in range(1, RENTERS + 1):
        kind = "new" if rng.random() < NEW else "returning"
        group = "A" if rng.random() < 0.5 else "B"
        seen = counts[(group, kind)]
        seen[0] += 1
        seen[1] += rng.random() < RATES[group][kind]
        if i % LOOK == 0:
            looks.append({key: tuple(value) for key, value in counts.items()})
    return looks


def gap(counts, kinds=("returning", "new")):
    """B's booking rate minus A's, in points, and the half-width of its 95% interval."""
    n_a, n_b = (sum(counts[(g, k)][0] for k in kinds) for g in "AB")
    p_a, p_b = (sum(counts[(g, k)][1] for k in kinds) / n for g, n in zip("AB", (n_a, n_b)))
    spread = math.sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
    return n_a, n_b, 100 * (p_b - p_a), 100 * 1.96 * spread


looks = run(1)
gaps = [gap(counts) for counts in looks]
xs = [(n_a + n_b) / 2_000 for n_a, n_b, *_ in gaps]  # renters in each group, in thousands
STEPS = [0, 2, 5, 11, 24]  # after 10, 30, 60, 120 and 250 thousand a group
shown = [(round(gaps[k][2], 2), round(gaps[k][3], 2)) for k in STEPS]
assert shown == [(-0.19, 0.84), (0.41, 0.48), (0.46, 0.34), (0.45, 0.24), (0.47, 0.17)]
assert [round(xs[k]) for k in STEPS] == [10, 30, 60, 120, 250]
# The spread shrinks with the square root of the renters: 25 times as many, a fifth as wide.
assert round(gaps[0][3] / gaps[24][3]) == 5
final, half = gaps[24][2], gaps[24][3]
z = final / (half / 1.96)
p_value = math.erfc(z / math.sqrt(2))  # two-sided: a gap this large either way, if B changed nothing
assert p_value < 1e-7


def signed(v):
    return f"{v:+.2f}".replace("-", "−")


def picture(upto, mark=None):
    k = STEPS[upto]
    upper = [(xs[i], gaps[i][2] + gaps[i][3]) for i in range(k + 1)]
    lower = [(xs[i], gaps[i][2] - gaps[i][3]) for i in range(k + 1)]
    return plot(
        ("renters a group (k)", 0, 260),
        ("B − A (points)", -1.5, 1.5),
        points=[point(xs[k], gaps[k][2], label=signed(gaps[k][2]) if k < 24 else None, mark=mark or "now")],
        lines=[
            line([(0, 0), (260, 0)], dashed=True),
            line(upper),
            line(lower),
            line([(xs[i], gaps[i][2]) for i in range(k + 1)], mark="now"),
            line([(xs[k], gaps[k][2] - gaps[k][3]), (xs[k], gaps[k][2] + gaps[k][3])], dashed=True),
        ],
    )


step(
    "A coin toss puts each renter in **A** (old ranking) or **B** (new). At 10,000 a group: −0.19 ± 0.84.",
    picture(0),
)
step(
    "The lines above and below are its 95% interval: at 30,000 a group, +0.41 ± 0.48. It holds 0.",
    picture(1),
)
step(
    "At 60,000 a group, +0.46 ± 0.34: all of the range is above 0. The week is not over, so it goes on.",
    picture(2),
)
step(
    "At 120,000, +0.45 ± 0.24: 4 times the renters of step 2, and a range half as wide.",
    picture(3),
)
step(
    "After the week, 250,000 a group: **+0.47 ± 0.17**. Of ranges made so, 95 in 100 hold the true gap.",
    picture(4, mark="done"),
)
