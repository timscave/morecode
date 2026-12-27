"""A price model with a feature that exists only after the bike sells: its error on bikes kept aside is too good to have."""

import random
import statistics

from visuals import line, plot, point, step


def solve(a, v):
    n = len(v)
    rows = [r[:] + [x] for r, x in zip(a, v)]
    for c in range(n):
        top = max(range(c, n), key=lambda r: abs(rows[r][c]))
        rows[c], rows[top] = rows[top], rows[c]
        for r in range(n):
            if r != c:
                f = rows[r][c] / rows[c][c]
                rows[r] = [x - f * y for x, y in zip(rows[r], rows[c])]
    return [rows[i][n] / rows[i][i] for i in range(n)]


def bikes(rng, n):
    """Made-up city bikes: the line ŷ = 640 − 45x plus a miss of about €40. A bike priced above the line sits
    longer on Cranklet before it sells (about 0.15 days for each euro), so its days to sell follow its price."""
    rows = []
    for _ in range(n):
        age = round(rng.uniform(1, 11), 1)
        price = round(640 - 45 * age + rng.gauss(0, 40))
        days = max(1, round(14 + 0.15 * (price - (640 - 45 * age)) + rng.gauss(0, 2)))
        rows.append((age, days, price))
    return rows


def fit(rows, columns):
    x = [[1] + [r[c] for c in columns] for r in rows]
    k = len(x[0])
    a = [[sum(r[i] * r[j] for r in x) for j in range(k)] for i in range(k)]
    return solve(a, [sum(r[i] * row[2] for r, row in zip(x, rows)) for i in range(k)])


def predict(w, row, columns):
    return w[0] + sum(wi * row[c] for wi, c in zip(w[1:], columns))


rng = random.Random(4)
TRAIN, KEPT = bikes(rng, 50), bikes(rng, 50)
AGE, AGE_AND_DAYS = [0], [0, 1]
w_age, w_days = fit(TRAIN, AGE), fit(TRAIN, AGE_AND_DAYS)
guess_age = [predict(w_age, r, AGE) for r in KEPT]
guess_days = [predict(w_days, r, AGE_AND_DAYS) for r in KEPT]
mae_age = statistics.mean(abs(g - r[2]) for g, r in zip(guess_age, KEPT))
mae_days = statistics.mean(abs(g - r[2]) for g, r in zip(guess_days, KEPT))
assert (round(mae_age), round(mae_days)) == (33, 10)


def picture(guesses):
    points = [point(g, r[2], "kept aside") for g, r in zip(guesses, KEPT)]
    return plot(("price it says (€)", 0, 700), ("real price (€)", 0, 700), points=points, lines=[line([(0, 0), (700, 700)], name="exact", dashed=True)], groups=("kept aside",))


step(f"50 bikes kept aside, priced from their age alone: off by €{mae_age:.0f} on average (MAE). The line is a price that is exact.", picture(guess_age))
step(f"Add the days each bike took to sell: the points move to the line, off by €{mae_days:.0f}. A great score.", picture(guess_days))
step(f"The days exist only once a bike has sold. When a seller lists it, the model has the age alone: €{mae_age:.0f} again.", picture(guess_age))
