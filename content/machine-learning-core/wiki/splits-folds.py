"""Five-fold cross-validation of a line on Cranklet's ten city bikes: each bike is held out once."""

import random

from visuals import line, plot, point, step

AGES = [1, 2, 2, 3, 4, 5, 6, 7, 9, 11]  # years, x
PRICES = [570, 530, 475, 570, 515, 405, 430, 325, 215, 115]  # euros they sold for, y
N = len(AGES)


def least_squares(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    w = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return w, my - w * mx


order = list(range(N))
random.Random(3).shuffle(order)
FOLDS = [sorted(order[2 * i : 2 * i + 2]) for i in range(5)]  # five folds of two bikes
assert sorted(i for fold in FOLDS for i in fold) == list(range(N))  # every bike is in one fold

lines, maes = [], []
for fold in FOLDS:
    kept = [i for i in range(N) if i not in fold]
    w, b = least_squares([AGES[i] for i in kept], [PRICES[i] for i in kept])
    lines.append((w, b))
    maes.append(sum(abs(w * AGES[i] + b - PRICES[i]) for i in fold) / len(fold))
assert [round(m, 2) for m in maes] == [20.31, 47.22, 56.24, 48.64, 50.4] and round(sum(maes) / 5, 2) == 44.56
assert [round(m) for m in maes] == [20, 47, 56, 49, 50]
mean = sum(maes) / 5
w_all, b_all = least_squares(AGES, PRICES)
mae_all = sum(abs(w_all * x + b_all - y) for x, y in zip(AGES, PRICES)) / N
assert (round(mean), round(mae_all)) == (45, 36)


def picture(k=None, gaps=True):
    held = FOLDS[k] if k is not None else []
    points = [point(AGES[i], PRICES[i], "held out" if i in held else "fitted", mark="now" if i in held else None) for i in range(N)]
    drawn = []
    if k is not None:
        w, b = lines[k]
        drawn.append(line(lambda x: w * x + b, name="ŷ", mark="now"))
        if gaps:
            drawn += [line([(AGES[i], PRICES[i]), (AGES[i], w * AGES[i] + b)], dashed=True) for i in held]
    return plot(("age (years)", 0, 12), ("price (€)", 0, 800), points=points, lines=drawn, groups=("fitted", "held out"))


step("Ten bikes are cut into five folds of two. Each round, one fold is held out and the line is fitted to the other eight.", picture())
for k, fold in enumerate(FOLDS):
    ages = " and ".join(str(AGES[i]) for i in fold)
    step(f"Round {k + 1}: the bikes of {ages} years are held out. The line is off by €{maes[k]:.2f} on them (MAE).", picture(k))
step(f"The five scores are €{', €'.join(f'{m:.2f}' for m in maes)}. Their mean, €{mean:.2f}, is the cross-validation score.", picture())
