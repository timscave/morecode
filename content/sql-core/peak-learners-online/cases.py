"""Sessions that touch, that start together, that are still going on, and a peak that is reached twice."""

from datetime import datetime, timedelta

import world

EXAMPLES = [
    {
        "study_sessions": [
            [1, 1, "2026-03-02 08:50:00", "2026-03-02 09:30:00"],
            [2, 2, "2026-03-02 09:10:00", "2026-03-02 09:40:00"],
            [3, 3, "2026-03-02 09:20:00", "2026-03-02 10:00:00"],
            [4, 4, "2026-03-02 09:30:00", "2026-03-02 10:10:00"],
        ]
    },
    {
        "study_sessions": [
            [1, 5, "2026-03-02 18:00:00", None],
            [2, 6, "2026-03-02 19:00:00", "2026-03-02 20:00:00"],
            [3, 7, "2026-03-02 20:00:00", "2026-03-02 21:00:00"],
        ]
    },
]
CASES = [
    {"study_sessions": []},
    {"study_sessions": [[1, 5, "2026-03-02 18:00:00", None]]},
    {"study_sessions": [[i, i, "2026-03-02 18:00:00", "2026-03-02 19:00:00"] for i in (1, 2, 3)]},
]


def generate(rng):
    for count, minutes, days in ((6, 30, 1), (12, 30, 1), (25, 60, 2), (60, 30, 3), (150, 15, 4)):
        rows = []
        for i in world.ids(rng, count):
            begin = world.moment(rng, days, minutes=minutes)
            end = datetime.fromisoformat(begin) + timedelta(minutes=rng.randint(1, 8) * minutes)
            rows.append([i, i, begin, world.maybe(rng, str(end), 0.05)])
        yield {"study_sessions": rows}
