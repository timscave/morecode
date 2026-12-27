"""Words as points: made-up vectors of two numbers for nine of Leafline's words, where words that
are used alike are near each other."""

import math

from visuals import column, plot, point, still

# Made up, to show the idea: a real model learns its vectors, with far more numbers each.
GROUPS = ("fruiting crops", "herbs", "weather")
WORDS = {
    "tomato": ((4, 3), "fruiting crops"),
    "pepper": ((3, 4), "fruiting crops"),
    "courgette": ((4.5, 1), "fruiting crops"),
    "basil": ((-3, 4), "herbs"),
    "mint": ((-4.5, 2), "herbs"),
    "parsley": ((-1.5, 5.5), "herbs"),
    "frost": ((1, -4.5), "weather"),
    "rain": ((-1, -3.5), "weather"),
    "sun": ((2, -2.5), "weather"),
}


def distance(a, b):
    (x1, y1), (x2, y2) = WORDS[a][0], WORDS[b][0]
    return math.hypot(x1 - x2, y1 - y2)


# Every word is nearer to each word of its own group than to any word of another.
for a, (_, group) in WORDS.items():
    mine = [distance(a, b) for b, (_, g) in WORDS.items() if g == group and b != a]
    others = [distance(a, b) for b, (_, g) in WORDS.items() if g != group]
    assert max(mine) < min(others), a

still(
    "Nine words of Leafline's questions as made-up vectors of 2 numbers. The circles, the squares and the triangles each sit together.",
    column(
        plot(
            ("1st number", -6, 6),
            ("2nd number", -6, 6),
            points=[point(x, y, group, label=word) for word, ((x, y), group) in WORDS.items()],
            groups=GROUPS,
            equal=True,
        ),
        title="Near means used alike",
    ),
)
