"""Two reviewers label the same 200 claims: how often they agree, how much of that chance alone
gives (kappa), and the same after the guide gets a rule."""

from visuals import grid, matrix, step

NAMES = ["upheld", "rejected"]
# Rows: Ana's label. Columns: Ben's label. 200 claims each time.
BEFORE = [[30, 20], [10, 140]]
AFTER = [[36, 6], [4, 154]]


def agreement(counts):
    n = sum(map(sum, counts))
    seen = (counts[0][0] + counts[1][1]) / n
    ana_yes = sum(counts[0]) / n
    ben_yes = (counts[0][0] + counts[1][0]) / n
    chance = ana_yes * ben_yes + (1 - ana_yes) * (1 - ben_yes)  # two people guessing at their own rates
    return seen, chance, (seen - chance) / (1 - chance)


seen, chance, kappa = agreement(BEFORE)
assert sum(map(sum, BEFORE)) == 200 and (seen, round(chance, 2), round(kappa, 2)) == (0.85, 0.65, 0.57)
after_seen, after_chance, after_kappa = agreement(AFTER)
assert sum(map(sum, AFTER)) == 200 and (after_seen, round(after_chance, 3), round(after_kappa, 2)) == (0.95, 0.674, 0.85)
SCALE = (0, 154)


def picture(after=None, now=None, done=None, bad=None, second_now=None):
    first = grid(BEFORE, "first 200", rows=NAMES, cols=NAMES, scale=SCALE, digits=0, now=now, done=done, bad=bad)
    second = grid(AFTER, "with the rule", rows=NAMES, cols=NAMES, scale=SCALE, digits=0, hide=None if after else lambda i, j: True, now=second_now)
    return matrix(first, second, signs="→")


step("Ana and Ben each label the same **200 claims**. Rows are Ana's labels, columns Ben's.", picture())
step(
    "They agree on 30 + 140 = **170**: 85%. They disagree on 20 + 10 = 30.",
    picture(done=[(0, 0), (1, 1)], bad=[(0, 1), (1, 0)]),
)
step(
    "Ana upholds 50 of 200, Ben 40. Guessing at those rates, they would agree **65%** of the time.",
    picture(now=[(0, 0), (1, 1)]),
)
step(
    "Kappa counts only what is beyond chance: (0.85 − 0.65) / (1 − 0.65) = **0.57**.",
    picture(now=[(0, 0), (1, 1)]),
)
step(
    'Most of the 30 were scratches. The guide adds "scratched is wear": on 200 new claims, κ = **0.85**.',
    picture(after=True, second_now=[(0, 0), (1, 1)]),
)
