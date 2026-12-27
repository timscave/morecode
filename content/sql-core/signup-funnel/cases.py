"""Steps out of order, steps taken twice, steps at the same moment, and learners who skip one."""

import world

STEPS = ["visited", "signed_up", "first_run", "first_solve"]
EXAMPLES = [
    {
        "events": [
            [1, 1, "visited", "2026-03-02 10:00:00"],
            [2, 1, "signed_up", "2026-03-02 10:05:00"],
            [3, 1, "first_run", "2026-03-02 10:20:00"],
            [4, 1, "first_solve", "2026-03-02 11:30:00"],
            [5, 2, "visited", "2026-03-02 10:02:00"],
            [6, 2, "first_run", "2026-03-02 10:12:00"],
            [7, 2, "signed_up", "2026-03-02 10:40:00"],
            [8, 3, "visited", "2026-03-02 12:00:00"],
        ]
    },
    {
        "events": [
            [1, 4, "visited", "2026-03-02 09:00:00"],
            [2, 4, "first_run", "2026-03-02 09:10:00"],
            [3, 4, "signed_up", "2026-03-02 09:20:00"],
            [4, 4, "first_run", "2026-03-02 09:30:00"],
            [5, 5, "signed_up", "2026-03-02 09:00:00"],
            [6, 6, "visited", "2026-03-02 09:00:00"],
            [7, 6, "signed_up", "2026-03-02 09:00:00"],
        ]
    },
]
CASES = [
    {"events": []},
    {"events": [[1, 1, "first_solve", "2026-03-02 09:00:00"]]},
    {"events": [[4 - n, 1, name, f"2026-03-02 09:0{n}:00"] for n, name in enumerate(STEPS)]},
]


def generate(rng):
    for people, count in ((3, 14), (5, 30), (10, 60), (20, 150), (40, 260)):
        who, rows = world.ids(rng, people), []
        for i in world.ids(rng, count):
            name = rng.choice(STEPS + STEPS[:2])
            rows.append([i, rng.choice(who), name, world.moment(rng, 2 + STEPS.index(name), minutes=60)])
        yield {"events": rows}
