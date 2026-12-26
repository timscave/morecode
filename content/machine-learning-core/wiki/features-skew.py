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
assert round(logs[5] / logs[2], 1) == 4.6 and SALES[5] / SALES[2] == 800

names = ["seller A", "seller B", "seller C", "seller D", "seller E", "seller F"]
still(
    "Six sellers' earlier sales. Seller F has 800 times the sales of seller C; as log₁₀(1 + sales) the ratio is 4.6, and the five others can be told apart.",
    column(bars(*[(n, v, f"{v:,}") for n, v in zip(names, SALES)]), title="Earlier sales"),
    column(bars(*[(n, v, f"{v:.2f}") for n, v in zip(names, logs)]), title="log₁₀(1 + sales)"),
)
