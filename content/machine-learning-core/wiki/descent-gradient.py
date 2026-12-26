"""The slope of the loss at w = 0 is the mean of 2 × error × age; the step is η times it."""

from visuals import column, line, plot, point, still

AGES = [1, 2, 2, 3, 4, 5, 6, 7, 9, 11]  # years, x
PRICES = [570, 530, 475, 570, 515, 405, 430, 325, 215, 115]  # euros they sold for, y
N = len(AGES)
B, ETA = 640, 0.01


def predict(w, x):
    return w * x + B


def loss(w):
    return sum((predict(w, x) - y) ** 2 for x, y in zip(AGES, PRICES)) / N


slope = 2 / N * sum((predict(0, x) - y) * x for x, y in zip(AGES, PRICES))
assert slope == 3_114 and round(loss(0)) == 71_955
errors = [predict(0, x) - y for x, y in zip(AGES, PRICES)]
assert errors == [70, 110, 165, 70, 125, 235, 210, 315, 425, 525]  # ŷ − y with w = 0: all above, so the slope is positive
step_size = ETA * slope
assert round(step_size, 1) == 31.1
# The slope is what a tiny change of w does to the loss.
tiny = 1e-6
assert abs((loss(tiny) - loss(0)) / tiny - slope) < 0.5

still(
    "At w = 0 every bike is predicted too high. Weighted by age, the errors give a slope of +3,114: the loss rises with w. The step goes the other way, by 0.01 × 3,114 = 31.1.",
    column(
        plot(
            ("w, weight (€ a year)", -60, 10),
            ("loss, in thousands", 0, 80),
            points=[point(0, loss(0) / 1000, label="w = 0", mark="now"), point(-step_size, loss(-step_size) / 1000, label="w = −31.1")],
            lines=[
                line(lambda x: loss(x) / 1000),
                line([(0, loss(0) / 1000), (-loss(0) / slope, 0)], dashed=True),
                line([(0, 3), (-step_size, 3)], arrow=True, mark="now"),
            ],
        )
    ),
)
