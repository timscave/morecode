"""Temperature on the same scores: they are divided by T before softmax. Five made-up scores for
the next token after “Cover the basil with”, as if these were the only tokens."""

import math

from visuals import bars, step

TOKENS = ["␣fleece", "␣cloth", "␣straw", "␣plastic", "␣snow"]
SCORES = [2.4, 1.4, 0.8, 0.4, -1.0]  # made up


def shares(t):
    powers = [math.exp(s / t) for s in SCORES]
    return [round(100 * p / sum(powers), 1) for p in powers]


def picture(found, now=0):
    return bars(*[(name, share, f"{share}%", None, "now" if i == now else None) for i, (name, share) in enumerate(zip(TOKENS, found))])


AT_1, AT_02, AT_2 = shares(1), shares(0.2), shares(2)
assert AT_1 == [57.5, 21.2, 11.6, 7.8, 1.9] and AT_02 == [99.3, 0.7, 0, 0, 0] and AT_2 == [38.4, 23.3, 17.2, 14.1, 7.0]
assert all(round(sum(found), 1) == 100 for found in (AT_1, AT_02, AT_2))
assert [round(s / 0.2, 1) for s in SCORES] == [12, 7, 4, 2, -5] and [s / 2 for s in SCORES] == [1.2, 0.7, 0.4, 0.2, -0.5]
GREEDY = [100, 0, 0, 0, 0]  # the limit as T goes to 0: all on the highest score

step("T = 1: softmax of the scores 2.4, 1.4, 0.8, 0.4 and −1 gives ␣fleece 57.5% and ␣cloth 21.2%.", picture(AT_1))
step("T = 0.2: the scores divided by 0.2 are 12, 7, 4, 2 and −5, far apart: ␣fleece gets 99.3%.", picture(AT_02))
step("T = 2: divided by 2 they are 1.2, 0.7, 0.4, 0.2 and −0.5, close: ␣fleece 38.4%, ␣snow 1.9% → 7.0%.", picture(AT_2))
step("T = 0 can't divide. It is taken as the limit: the highest score gets all, ␣fleece 100%.", picture(GREEDY))
