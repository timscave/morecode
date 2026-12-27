"""Top-k and top-p on the same shares: each keeps the likeliest tokens and shares 100% again among
them. Six made-up scores after “Water the basil in the”, at T = 1, as if these were the only tokens.
When both are used, these numbers apply top-k first, then top-p on what is left; the order
depends on the library."""

import math

from visuals import bars, step

TOKENS = ["␣morning", "␣evening", "␣pot", "␣shade", "␣sink", "␣rain"]
SCORES = [3.0, 2.0, 1.2, 0.6, 0.2, -0.3]  # made up, highest first


def softmax(scores):
    powers = [math.exp(s) for s in scores]
    return [p / sum(powers) for p in powers]


SHARES = softmax(SCORES)


def again(kept):
    """The kept tokens share 100% again, in proportion; the rest get 0."""
    total = sum(SHARES[i] for i in kept)
    return [SHARES[i] / total if i in kept else 0.0 for i in range(len(TOKENS))]


def top_k(shares, k):
    return set(sorted(range(len(shares)), key=lambda i: -shares[i])[:k])


def top_p(shares, p):
    """The fewest likeliest tokens whose shares add up to p or more."""
    kept, total = set(), 0.0
    for i in sorted(range(len(shares)), key=lambda i: -shares[i]):
        if total >= p:
            break
        kept.add(i)
        total += shares[i]
    return kept


def percent(shares):
    return [round(100 * s, 1) for s in shares]


ALL = percent(SHARES)
K3 = percent(again(top_k(SHARES, 3)))
P80 = percent(again(top_p(SHARES, 0.8)))
BOTH = percent(again(top_k(SHARES, 3) & top_p(again(top_k(SHARES, 3)), 0.8)))
OTHER_ORDER = percent(again(top_p(SHARES, 0.8) & top_k(again(top_p(SHARES, 0.8)), 3)))
assert ALL == [58.1, 21.4, 9.6, 5.3, 3.5, 2.1] and round(sum(ALL), 1) == 100
assert K3 == [65.2, 24.0, 10.8, 0, 0, 0] and P80 == K3
assert round(ALL[0] + ALL[1], 1) == 79.5 and round(ALL[0] + ALL[1] + ALL[2], 1) == 89.1
assert BOTH == [73.1, 26.9, 0, 0, 0, 0]  # top-p at 0.8 of the three: 65.2 + 24.0 = 89.2 is enough
assert OTHER_ORDER == K3  # top-p first keeps 3, and top-k keeping 3 then keeps them all


def picture(found, now=()):
    marks = ["bad" if s == 0 else "now" if i in now else None for i, s in enumerate(found)]
    return bars(*[(name, s, "cut" if s == 0 else f"{s}%", None, mark) for name, s, mark in zip(TOKENS, found, marks)])


step("At T = 1 every token keeps a share: ␣morning 58.1%, and the tail, ␣sink and ␣rain, 5.6% together.", picture(ALL))
step("**Top-k, keeping 3**: keep the 3 likeliest and share 100% among them: ␣morning 65.2%.", picture(K3))
step("**Top-p at 0.8**: keep the fewest likeliest that reach 80%. ␣morning and ␣evening make 79.5%, so ␣pot is kept too: 3 again.", picture(P80, now={2}))
step("Top-k keeping 3, then top-p at 0.8 on the new shares: 65.2 + 24.0 = 89.2% is enough, so 2 are left.", picture(BOTH))
