"""How to share one compute budget between size and data. First column: the loss that the formula
fitted by "Training Compute-Optimal Large Language Models" (2022), Appendix D.2 equation 10 and its
constants E = 1.693, A = 406.4, B = 410.7, α = 0.339, β = 0.285 (Table 3 of the 2024 replication by Besiroglu and others, which gives the unrounded values of the printed 1.69, 0.34 and 0.28), gives for models of different sizes, each
trained on as many tokens as the same compute allows (C = 6 N D, Leafline's 1.946 × 10^20). The fit is
the paper's third method, to MassiveText and its tokenizer: its numbers are not Leafline's. Second
column: what each paper says to do with 10 times the compute, from the exponents of Kaplan's Table 6
(0.73 and 0.27) and Chinchilla's Table 2 (0.50 and 0.50 for method 1, 0.46 and 0.54 for method 3)."""

import math

from visuals import column, line, plot, point, records, still

E, A, B, ALPHA, BETA = 1.693, 406.4, 410.7, 0.339, 0.285
PRINTED = (1.69, 0.34, 0.28)  # the rounded constants of the printed paper: the bottom moves to 43 tokens a parameter
PARAMETERS = 1_273_595_904
TOKENS = 20 * PARAMETERS
BUDGET = 6 * PARAMETERS * TOKENS  # operations


def loss(parameters, tokens):
    return E + A / parameters**ALPHA + B / tokens**BETA


def at_budget(log_n):
    n = 10**log_n
    return loss(n, BUDGET / (6 * n))


assert round(BUDGET / 1e20, 3) == 1.946
# The bottom of the bowl, by a fine search over sizes.
grid = [8.0 + i / 1000 for i in range(2201)]
bottom = min(grid, key=at_budget)
low = at_budget(bottom)
n_best, d_best = 10**bottom, BUDGET / 6 / 10**bottom
assert round(n_best / 1e9, 2) == 1.06 and round(d_best / 1e9, 1) == 30.6 and round(d_best / n_best) == 29
assert round(low, 3) == 2.469
leafline = at_budget(math.log10(PARAMETERS))
assert round(leafline, 3) == 2.47 and round(leafline - low, 3) == 0.001  # 20 per parameter is 0.001 above the bottom
# Far from the bottom the loss is higher by an order of magnitude more.
small, big = at_budget(math.log10(2e8)), at_budget(math.log10(5e9))
assert round(small, 3) == 2.579 and round(big, 3) == 2.559
assert round(small - low, 2) == 0.11 and round(big - low, 2) == 0.09
assert round(BUDGET / (6 * 2e8) / 2e8) == 811 and round(BUDGET / (6 * 5e9) / 5e9, 1) == 1.3
# With the printed, rounded constants the bottom is at 43 tokens a parameter, as the first version of this picture drew it.
printed_at = lambda x: PRINTED[0] + A / (10**x) ** PRINTED[1] + B / (BUDGET / 6 / 10**x) ** PRINTED[2]
assert round(BUDGET / 6 / (10 ** min(grid, key=printed_at)) ** 2) == 43
# Within 0.01 of the bottom for sizes from 0.6 to 1.8 billion parameters: from about 81 down to 10 tokens per parameter.
near = [n for n in grid if at_budget(n) < low + 0.01]
assert round(10 ** min(near) / 1e9, 1) == 0.6 and round(10 ** max(near) / 1e9, 1) == 1.8
assert [round(BUDGET / 6 / (10**n) ** 2) for n in (min(near), max(near))] == [81, 10]

# What to do with 10 times the compute: sizes and tokens each grow by 10^exponent.
ROWS = {"2020 paper": (0.73, 0.27), "2022 method 1": (0.50, 0.50), "2022 method 3": (0.46, 0.54)}
GROWTH = {name: (round(10**a, 1), round(10**b, 1)) for name, (a, b) in ROWS.items()}
assert GROWTH == {"2020 paper": (5.4, 1.9), "2022 method 1": (3.2, 3.2), "2022 method 3": (2.9, 3.5)}
# Whatever the exponents, size times tokens grows 10 times, as C = 6 N D.
assert all(abs(a + b - 1) < 1e-9 for a, b in ROWS.values())

still(
    "First: tokens a parameter as labels; lowest at 29, the ringed 20 only 0.001 higher. Second: 10× compute.",
    column(
        plot(
            ("log10 of parameters", 8.2, 9.8),
            ("loss by the fit", 2.45, 2.6),
            points=[
                point(math.log10(2e8), small, label="811"),
                point(bottom, low, label="29"),
                point(math.log10(PARAMETERS), leafline, mark="now"),
                point(math.log10(5e9), big, label="1.3"),
            ],
            lines=[line(at_budget, name="fit")],
        ),
        title="The same compute, different sizes",
        note="Chinchilla's formula, 1.946 × 10²⁰ operations",
    ),
    column(
        records(
            ["paper", "size ×", "tokens ×"],
            [[name, GROWTH[name][0], GROWTH[name][1]] for name in ROWS],
            focus="size ×",
        ),
        title="With 10 times the compute",
        note="from the papers' exponents",
    ),
)
