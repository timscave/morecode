"""Topics with one problem, with equal ones, and with unknown minutes."""

import world

EXAMPLES = [
    {
        "problems": [
            [1, "Two Bowls", "arrays", 10],
            [2, "Lost Keys", "arrays", 20],
            [3, "Train Yard", "graphs", 45],
            [4, "Night Shift", "graphs", 30],
            [5, "Glass Bridge", "graphs", 30],
            [6, "Paper Maze", "graphs", None],
        ]
    },
    {"problems": [[1, "Tiny Clock", "trees", 25], [2, "River Yard", "strings", 15], [3, "Quiet Maze", "strings", 15], [4, "Winter Keys", "strings", 16]]},
]
CASES = [
    {"problems": []},
    {"problems": [[1, "Tiny Clock", "trees", None], [2, "River Yard", "trees", None]]},
    {"problems": [[1, "Tiny Clock", "trees", 10], [2, "River Yard", "trees", None], [3, "Lost Keys", "trees", 11]]},
]


def generate(rng):
    for count in (5, 8, 15, 30, 60, 120):
        yield {"problems": world.only("problems", world.problems(rng, count), "id", "title", "topic", "minutes")}
