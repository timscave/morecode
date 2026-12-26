"""The two penalties of one weight: L2 costs its square, L1 its size. Near 0 the square is almost
flat, and the size is not."""

from visuals import column, line, plot, still

AXES = ("weight w", -2, 3), ("penalty", 0, 4)
WEIGHTS = [w / 50 for w in range(-100, 101)]  # from −2 to 2, with room on the right for the names

assert (0.1**2, abs(-0.1)) == (0.010000000000000002, 0.1)  # a small weight: L2 asks 0.01, L1 0.1
assert (2**2, abs(2)) == (4, 2)  # a big one: L2 asks 4, L1 2
# The slope towards 0: at w = 0.1, L2's is 2w = 0.2 and falls to 0; L1's stays 1.
assert round(((0.1 + 1e-6) ** 2 - 0.1**2) / 1e-6, 3) == 0.2

still(
    "The penalty of one weight. L2, w², is nearly flat near 0, so it stops pushing a small weight; L1, |w|, pushes at the same slope all the way to 0.",
    column(
        plot(
            *AXES,
            lines=[line([(w, w * w) for w in WEIGHTS], name="L2: w²", mark="now"), line([(w, abs(w)) for w in WEIGHTS], name="L1: |w|")],
        ),
        note="at w = ±0.1: L2 asks 0.01, L1 0.1",
    ),
)
