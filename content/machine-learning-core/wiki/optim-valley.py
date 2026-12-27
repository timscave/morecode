"""Plain steps and steps with momentum on the same loss of two weights: a narrow valley, from the same start.
The loss is made up, of the shape that two measures of an apple that move together give."""

from visuals import level, line, plot, point, step

TARGET = (1.0, 1.0)
START = (-1.0, 3.0)
BETA = 0.9


def loss(w1, w2):
    d1, d2 = w1 - TARGET[0], w2 - TARGET[1]
    return 0.5 * (d1 * d1 + 0.99 * d1 * d2 + 0.25 * d2 * d2)


def gradient(w1, w2):
    d1, d2 = w1 - TARGET[0], w2 - TARGET[1]
    return (d1 + 0.495 * d2, 0.495 * d1 + 0.25 * d2)


def plain(eta, steps):
    w, path = START, [START]
    for _ in range(steps):
        g = gradient(*w)
        w = (w[0] - eta * g[0], w[1] - eta * g[1])
        path.append(w)
    return path


def momentum(eta, steps):
    """u ← β u + gradient, then w ← w − η u (u is the velocity): the form of PyTorch's SGD, with no 1 − β."""
    w, u, path = START, (0.0, 0.0), [START]
    for _ in range(steps):
        g = gradient(*w)
        u = (BETA * u[0] + g[0], BETA * u[1] + g[1])
        w = (w[0] - eta * u[0], w[1] - eta * u[1])
        path.append(w)
    return path


def minus(n, digits=2):
    return f"{n:.{digits}f}".replace("-", "−")


# The first steps, by hand: the gradient at the start is (−2 + 0.495 × 2, 0.495 × (−2) + 0.25 × 2) = (−1.01, −0.49).
assert round(loss(*START), 2) == 0.52 and [round(g, 2) for g in gradient(*START)] == [-1.01, -0.49]
fast, slow, heavy = plain(1.5, 100), plain(0.2, 100), momentum(0.5, 100)
assert [round(x, 3) for x in fast[1]] == [0.515, 3.735]  # 1.5 × 1.01 = 1.515 up, 1.5 × 0.49 = 0.735 up
assert [round(x, 3) for x in slow[1]] == [-0.798, 3.098] and [round(x, 3) for x in heavy[1]] == [-0.495, 3.245]
# The first step of momentum is the plain step of its rate (u is the gradient); the second adds 0.9 of the first.
assert [round(x, 3) for x in heavy[2]] == [round(heavy[1][0] - 0.5 * (0.9 * -1.01 + gradient(*heavy[1])[0]), 3), round(heavy[1][1] - 0.5 * (0.9 * -0.49 + gradient(*heavy[1])[1]), 3)]
# Plain steps at 1.5 bounce: the part of w across the valley changes sign at each of 12 steps.
across = [(w[0] - TARGET[0]) * 0.8955 + (w[1] - TARGET[1]) * 0.4451 for w in fast]  # along the steep direction
assert all(a * b < 0 for a, b in zip(across[:13], across[1:13]))
# At 100 steps momentum is the nearest to the bottom by a wide margin, and plain 0.2 has the most left.
at = {n: [loss(*p[n]) for p in (fast, slow, heavy)] for n in (12, 100)}
assert [round(v, 4) for v in at[12]] == [0.0298, 0.0146, 0.0708]
assert [round(v, 4) for v in at[100]] == [0.0043, 0.0122, 0.0002]


def rings():
    return [level(loss, h, TARGET, dashed=True) for h in (0.02, 0.1, 0.3)]


def picture(runs=(), named=False):
    """runs: (name, path, count) of up to three runs; each point is the run's place after `count` steps. The run drawn
    in the colour of the step is the last; names are written only when all three are, as they would meet otherwise."""
    points = [point(*TARGET, mark="done")]
    lines = []
    for n, (name, path, count) in enumerate(runs):
        named_here = named and name != "η = 0.2"  # the creeping run is named by a short line to a free place: see below
        lines.append(line(path[: count + 1], name=name if named_here else None, mark=None if named or n < len(runs) - 1 else "now"))
    # A fixed count of lines and points, so that they slide: runs not begun yet are at the start.
    while len(lines) < 3:
        lines.append(line([START, START]))
    # The name of η = 0.2 is written at the end of a short line from its last place to the left of the scribble of η = 1.5.
    creeping = [(n, path, count) for n, (name, path, count) in enumerate(runs) if name == "η = 0.2"]
    if named and creeping:
        _, path, count = creeping[0]
        lines.append(line([path[count], (-0.95, 2.55)], name="η = 0.2"))
    else:
        lines.append(line([START, START]))
    points += [point(*path[count], mark=None if named else "now") for _, path, count in runs]
    points += [point(*START)] * (4 - len(points))
    return plot(("w₁, on the width", -1.5, 2.0), ("w₂, on the height", 0.0, 4.5), points=points, lines=[*rings(), *lines], equal=True)


step(
    "The loss of two weights has a narrow valley. From w = (−1, 3) it is **0.52**, and the gradient is (−1.01, −0.49).",
    picture(),
)
step(
    "Plain steps, η = 1.5: the first is 1.5 × gradient, up to (0.52, 3.74). After 12 steps they have bounced from wall to wall, loss **0.0298**.",
    picture([("η = 1.5", fast, 12)]),
)
step(
    "Plain steps, η = 0.2: no bounce, but 12 steps only creep along the floor. The loss is **0.0146**.",
    picture([("η = 0.2", slow, 12)]),
)
step(
    "Momentum, β = 0.9, η = 0.5: it swings across too, and after 12 steps its loss, **0.0708**, is the highest of the three.",
    picture([("momentum", heavy, 12)]),
)
step(
    "After 100 steps: plain η = 1.5 has **0.0043**, plain η = 0.2 has **0.0122**. Momentum, whose pushes along the floor add up, has **0.0002**.",
    picture([("η = 1.5", fast, 100), ("η = 0.2", slow, 100), ("momentum", heavy, 100)], named=True),
)
