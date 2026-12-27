"""The dot product and the cosine similarity of the made-up vectors of `token-points`: the dot
product grows with a vector's length, and the cosine only says how close the two directions are."""

import math

from visuals import column, line, plot, records, still

TOMATO, PEPPER, BASIL = (4, 3), (3, 4), (-3, 4)  # as in token-points
LONG = (6, 8)  # pepper's vector, twice as long


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def length(a):
    return math.sqrt(dot(a, a))


def cosine(a, b):
    return dot(a, b) / (length(a) * length(b))


assert (length(TOMATO), length(PEPPER), length(LONG)) == (5, 5, 10)
assert (dot(TOMATO, PEPPER), cosine(TOMATO, PEPPER)) == (24, 0.96)
assert (dot(TOMATO, LONG), cosine(TOMATO, LONG)) == (48, 0.96)
assert (dot(TOMATO, BASIL), cosine(TOMATO, BASIL)) == (0, 0)


def arrow(to, name, mark=None):
    return line([(0, 0), to], name=name, arrow=True, mark=mark)


still(
    "tomato and pepper: dot product 4 × 3 + 3 × 4 = 24, cosine 24 / (5 × 5) = 0.96. Twice as long, the dot product doubles and the cosine stays.",
    column(
        plot(
            ("1st number", -4, 8),
            ("2nd number", 0, 9),
            lines=[arrow(TOMATO, "tomato", "now"), arrow(PEPPER, "pepper"), arrow(BASIL, "basil"), arrow(LONG, "2 × pepper")],
            equal=True,
        ),
        title="Four vectors",
    ),
    column(
        records(
            ["tomato and", "dot", "cosine"],
            [
                ["pepper", dot(TOMATO, PEPPER), f"{cosine(TOMATO, PEPPER):.2f}"],
                ["2 × pepper", dot(TOMATO, LONG), f"{cosine(TOMATO, LONG):.2f}"],
                ["basil", dot(TOMATO, BASIL), f"{cosine(TOMATO, BASIL):.0f}"],
            ],
            focus="cosine",
        ),
        title="Lengths 5, 5, 10 and 5",
    ),
)
