"""A skewed amount, and its logarithm: six sellers by their earlier sales."""

import math

from visuals import bars, column, still

SALES = [0, 2, 5, 12, 40, 4_000]  # the earlier sales of six sellers (assumed)
logs = [math.log10(1 + x) for x in SALES]
assert [round(v, 2) for v in logs] == [0, 0.48, 0.78, 1.11, 1.61, 3.60]
mean = sum(SALES) / len(SALES)
spread = math.sqrt(sum((x - mean) ** 2 for x in SALES) / len(SALES))
z = [(x - mean) / spread for x in SALES]
assert max(z[:5]) - min(z[:5]) < 0.03 and all(-0.46 < v < -0.42 for v in z[:5]) and round(z[5], 1) == 2.2  # standardised, the five are within 0.03 of each other
assert (logs[0], round(logs[4], 2), round(logs[5], 2)) == (0, 1.61, 3.60)  # as logs, A to E run from 0 to 1.61, and F is 3.60
assert SALES[5] / SALES[2] == 800

names = ["seller A", "seller B", "seller C", "seller D", "seller E", "seller F"]
still(
    "Standardised, A to E are within 0.03 of each other; as log₁₀(1 + sales) they run 0 to 1.61, F at 3.60.",
    column(bars(*[(n, v, f"{v:,}") for n, v in zip(names, SALES)]), title="Earlier sales"),
    column(bars(*[(n, v, f"{v:.2f}") for n, v in zip(names, logs)]), title="log₁₀(1 + sales)"),
)
