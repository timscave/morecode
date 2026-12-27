"""Returns on day 6, 7 and 8, several on one day, groups of which nobody returned, and the end of a month."""

from datetime import date, datetime, timedelta

import world

EXAMPLES = [
    {
        "learners": [[1, "2026-03-02"], [2, "2026-03-02"], [3, "2026-03-02"], [4, "2026-03-03"]],
        "submissions": [
            [1, 1, "2026-03-09 00:00:00"],
            [2, 1, "2026-03-09 21:30:00"],
            [3, 2, "2026-03-08 23:59:00"],
            [4, 3, "2026-03-09 10:00:00"],
            [5, 4, "2026-03-11 10:00:00"],
        ],
    },
    {
        "learners": [[5, "2026-02-25"], [6, "2026-02-25"]],
        "submissions": [[1, 5, "2026-02-25 12:00:00"], [2, 6, "2026-03-04 12:00:00"]],
    },
]
CASES = [
    {"learners": [], "submissions": []},
    {"learners": [[1, "2026-03-02"]], "submissions": []},
    {
        "learners": [[1, "2026-03-02"], [2, "2026-03-02"], [3, "2026-03-02"]],
        "submissions": [[1, 1, "2026-03-09 08:00:00"], [2, 2, "2026-03-09 23:59:59"], [3, 3, "2026-03-10 00:00:00"]],
    },
]


def generate(rng):
    for people, days, count in ((6, 2, 14), (10, 3, 30), (20, 4, 60), (40, 6, 120), (80, 10, 250)):
        rows = world.only("learners", world.learners(rng, people), "id", "joined_on")
        for row in rows:
            row[1] = world.day(rng, days, date(2026, 2, 26))
        found = []
        for i in world.ids(rng, count):
            who, joined = rng.choice(rows)
            at = datetime.fromisoformat(joined) + timedelta(days=rng.choice([0, 1, 6, 7, 7, 8]), minutes=rng.randrange(1440))
            found.append([i, who, str(at)])
        yield {"learners": rows, "submissions": found}
