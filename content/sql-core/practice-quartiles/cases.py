"""Numbers of learners that four does not divide, equal minutes across a cut, and long sessions."""

from datetime import datetime, timedelta

import world

EXAMPLES = [
    {
        "study_sessions": [
            [1, 1, "2026-03-02 08:50:00", "2026-03-02 09:30:00"],
            [2, 2, "2026-03-02 09:10:00", "2026-03-02 09:40:00"],
            [3, 3, "2026-03-02 09:20:00", "2026-03-02 10:35:00"],
            [4, 4, "2026-03-02 09:40:00", "2026-03-02 10:10:00"],
            [5, 5, "2026-03-03 18:00:00", "2026-03-03 18:20:00"],
            [6, 1, "2026-03-04 18:00:00", "2026-03-04 18:25:00"],
            [7, 2, "2026-03-05 18:00:00", None],
        ]
    },
    {"study_sessions": [[1, 8, "2026-03-02 23:30:00", "2026-03-03 00:30:00"], [2, 4, "2026-03-02 10:00:00", "2026-03-02 11:00:00"], [3, 6, "2026-03-02 10:00:00", None]]},
]
CASES = [{"study_sessions": []}, {"study_sessions": [[1, 6, "2026-03-02 10:00:00", None]]}]


def generate(rng):
    for people, count in ((4, 8), (6, 15), (9, 25), (11, 40), (22, 80), (35, 150)):
        who, rows = world.ids(rng, people), []
        for i in world.ids(rng, count):
            begin = world.moment(rng, minutes=5)
            end = datetime.fromisoformat(begin) + timedelta(minutes=rng.randint(1, 18) * 10)
            rows.append([i, rng.choice(who), begin, world.maybe(rng, end, 0.1)])
        yield {"study_sessions": rows}
