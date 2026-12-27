"""Loss against compute, from the formula that "Scaling Laws for Neural Language Models" (2020) fitted:
equation 1.3 and Table 5, L(C) = (Cc / C)^0.050 with Cc = 3.1 × 10^8, C in PF-days (one PF-day is
10^15 operations a second for a day, 8.64 × 10^19 operations). Measured by the paper on decoder
transformers of 768 to 1.5 billion non-embedding parameters trained on WebText2; the constant Cc
depends on that text and its tokenizer. The paper's own runs reach about 1 PF-day."""

import math

from visuals import column, line, plot, point, still

ALPHA, CC = 0.050, 3.1e8


def loss(log_c):
    return (CC / 10**log_c) ** ALPHA


# Ten times the compute multiplies the loss by 10^-0.05, whatever the compute.
FACTOR = 10**-ALPHA
assert round(FACTOR, 3) == 0.891
assert all(abs(loss(x + 1) / loss(x) - FACTOR) < 1e-12 for x in (-4, -1, 0))
LOW, HIGH = round(loss(-1), 2), round(loss(0), 2)
assert (LOW, HIGH) == (2.98, 2.66)
assert round(1 - HIGH / LOW, 2) == 0.11  # 11% lower; the printed numbers give 10.7%, so say "about 11%"
# Leafline's run in the same unit, for the text: 6 N D operations.
PF_DAY = 1e15 * 86_400
PARAMETERS = 1_273_595_904
LEAFLINE = 6 * PARAMETERS * 20 * PARAMETERS / PF_DAY
assert round(LEAFLINE, 2) == 2.25

still(
    "The fitted loss falls about 11% for each tenfold of compute: 2.98 at 0.1 PF-day, 2.66 at 1. Drawn over the paper's runs, which end near 1 PF-day.",
    column(
        plot(
            ("log10 of PF-days", -4, 1),
            ("test loss", 2.0, 4.5),
            points=[point(-1, loss(-1), label="2.98", mark="now"), point(0, loss(0), label="2.66", mark="now")],
            lines=[
                line(loss, name="fit"),
                line([(-1, loss(-1)), (0, loss(-1))], dashed=True),
                line([(0, loss(-1)), (0, loss(0))], dashed=True),
            ],
        ),
        title="Loss by the first paper's fit",
        note="the paper's constants",
    ),
)
