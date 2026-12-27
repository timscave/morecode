"""How much the first reading still changes the state after more steps, worked out: the slope of
each step, w × (1 − h²), multiplied over the steps. The same product is the size of the gradient that
gets back to the first step."""

import math
import random

from visuals import bars, still, step

WX, WH = 1.2, 0.9  # as in the unrolled picture
rng = random.Random(4)
X = [0.8] + [round(rng.uniform(0.0, 0.4), 2) for _ in range(29)]  # a door opens, then 29 quiet readings


def states(xs):
    h, found = 0.0, []
    for x in xs:
        h = math.tanh(WX * x + WH * h)
        found.append(h)
    return found


H = states(X)


def reach(T):
    """∂h_T / ∂x₁: the first reading's weight and slope, then w_h × slope at each later step."""
    value = WX * (1 - H[0] ** 2)
    for t in range(1, T):
        value *= WH * (1 - H[t] ** 2)
    return value


# Nudge the first reading by a millionth and compare with the product.
for T in (1, 5, 10):
    bumped = states([X[0] + 1e-6] + X[1:])
    assert abs((bumped[T - 1] - H[T - 1]) / 1e-6 - reach(T)) < 1e-4 * max(reach(T), 1e-3) + 1e-9

CHECKS = (1, 5, 10, 20, 30)
values = {T: reach(T) for T in CHECKS}
assert 0.5 < values[1] < 1.0 and values[30] < 1e-3
assert all(values[a] > values[b] for a, b in zip(CHECKS, CHECKS[1:]))


# Most of the fall is tanh's slope: the weight alone, 0.9 at each of the 29 later steps, leaves 0.047;
# and with these readings the slope is far below 1. With 0 for each reading after the first the slope
# stays near 1, and 30 readings leave 0.0059.
assert round(WH**29, 3) == 0.047
quiet = states([X[0]] + [0.0] * 29)
spare = WX * (1 - quiet[0] ** 2)
for t in range(1, 30):
    spare *= WH * (1 - quiet[t] ** 2)
assert round(spare, 4) == 0.0059


def text(v):
    """Two significant digits, written out without an exponent."""
    return f"{v:.{1 - math.floor(math.log10(v))}f}"


def picture(upto):
    # The bars take the rounded numbers: the last digits of tanh differ from one machine to another.
    return bars(
        *(
            (f"after {T}", float(text(values[T])) if T <= upto else 0, text(values[T]) if T <= upto else "not read yet", None, "now" if T == upto else None)
            for T in CHECKS
        )
    )


v = values
step(f"After 1 reading, a change of 1 in the first reading changes the state by {text(v[1])}. That is its whole effect.", picture(1))
step(f"After 5 readings, by {text(v[5])}. Each step multiplies it by the weight and by 1 − h².", picture(5))
step(f"After 10 readings, by {text(v[10])}.", picture(10))
step(f"After 20 readings, 3 hours 20 minutes later, by {text(v[20])}.", picture(20))
step(f"After 30 readings, 5 hours later, by {text(v[30])}, about 10⁻¹⁰ with these readings. The state hardly knows the door opened.", picture(30))
