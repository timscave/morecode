"""Bookings that touch, that lie inside each other, that are equal, and the same time in two rooms."""

from datetime import datetime, timedelta

import world

EXAMPLES = [
    {
        "bookings": [
            [1, "Loft", "2026-03-02 10:00:00", "2026-03-02 12:00:00"],
            [2, "Loft", "2026-03-02 11:00:00", "2026-03-02 13:00:00"],
            [3, "Loft", "2026-03-02 13:00:00", "2026-03-02 14:00:00"],
            [4, "Quiet Room", "2026-03-02 10:00:00", "2026-03-02 12:00:00"],
        ]
    },
    {
        "bookings": [
            [5, "Loft", "2026-03-02 14:00:00", "2026-03-02 15:00:00"],
            [6, "Loft", "2026-03-02 09:00:00", "2026-03-02 18:00:00"],
            [7, "Loft", "2026-03-02 09:30:00", "2026-03-02 10:00:00"],
        ]
    },
]
CASES = [
    {"bookings": []},
    {"bookings": [[i, "Loft", "2026-03-02 10:00:00", "2026-03-02 11:00:00"] for i in (1, 2, 3)]},
    {"bookings": [[1, "Loft", "2026-03-02 23:00:00", "2026-03-03 01:00:00"], [2, "Loft", "2026-03-03 00:30:00", "2026-03-03 02:00:00"]]},
]


def generate(rng):
    for count, days in ((6, 1), (10, 1), (20, 3), (40, 4), (90, 10)):
        rows = []
        for i in world.ids(rng, count):
            begin = world.moment(rng, days, minutes=60)
            end = datetime.fromisoformat(begin) + timedelta(hours=rng.randint(1, 5))
            rows.append([i, rng.choice(["Loft", "Quiet Room", "Cellar"]), begin, str(end)])
        yield {"bookings": rows}
