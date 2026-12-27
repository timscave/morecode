"""Clipping a gradient by its norm keeps its direction; clipping each number does not. The gradient of two weights is
(3, 4), assumed: a batch of bruised apples, when most batches give a norm near 1."""

import math

from visuals import line, plot, point, step

G = (3.0, 4.0)
LIMIT = 1.0


def norm(v):
    return math.hypot(*v)


def by_norm(v, c):
    """g × min(1, c / ‖g‖): shorter if it is longer than c, as it is, and the direction is the same."""
    k = min(1.0, c / norm(v))
    return (v[0] * k, v[1] * k)


def by_value(v, c):
    return tuple(max(-c, min(c, x)) for x in v)


def angle(v):
    return math.degrees(math.atan2(v[1], v[0]))


a, b = by_norm(G, LIMIT), by_value(G, LIMIT)
assert norm(G) == 5.0 and tuple(round(x, 2) for x in a) == (0.6, 0.8) and abs(norm(a) - 1) < 1e-12
assert abs(angle(a) - angle(G)) < 1e-9 and round(angle(G), 1) == 53.1
assert b == (1.0, 1.0) and round(angle(b), 1) == 45.0 and round(norm(b), 2) == 1.41
assert by_norm((0.3, 0.4), LIMIT) == (0.3, 0.4)  # a gradient with a norm of 0.5 is left alone


def arrow(v, name, mark=None):
    return line([(0, 0), v], arrow=True, name=name, mark=mark)


def picture(shown, now):
    """shown: how many of the three arrows are drawn; the others sit at the origin so that the picture keeps its lines."""
    vs = [(G, "g"), (a, "by norm"), (b, "by value")]
    lines = []
    for k, (v, name) in enumerate(vs):
        if k < shown:
            lines.append(arrow(v, name if k == now else None, "now" if k == now else None))
        else:
            lines.append(line([(0, 0), (0, 0)]))
    return plot(("gradient of w₁", 0, 4), ("gradient of w₂", 0, 5), points=[point(0, 0)], lines=lines, equal=True)


step("A batch gives the gradient g = (3, 4), whose norm is **5**: the root of 3² + 4². Most batches give a norm near 1.", picture(1, 0))
step("**Clip by norm** with a limit of 1: times 1 / 5, so g becomes (0.6, 0.8). Norm **1**, and the same direction, 53.1° up.", picture(2, 1))
step("**Clip by value** to ±1: (1, 1). Its norm is 1.41, and its direction changed to 45°: the step now goes another way.", picture(3, 2))
