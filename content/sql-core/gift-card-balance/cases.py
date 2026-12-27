"""Movements at the same moment, ids that do not follow the time, and several cards."""

import world

EXAMPLES = [
    {
        "card_movements": [
            [1, 1, "20.00", "2026-03-01 09:00:00"],
            [2, 1, "-6.90", "2026-03-02 08:15:00"],
            [3, 2, "10.00", "2026-03-02 09:55:00"],
            [4, 1, "-5.00", "2026-03-06 08:20:00"],
            [5, 2, "-4.00", "2026-03-02 10:01:00"],
        ]
    },
    {
        "card_movements": [
            [4, 7, "-3.00", "2026-03-04 12:00:00"],
            [6, 7, "15.00", "2026-03-03 12:00:00"],
            [8, 7, "-2.00", "2026-03-04 12:00:00"],
        ]
    },
]
CASES = [{"card_movements": []}, {"card_movements": [[1, 1, "-5.00", "2026-03-03 12:00:00"]]}]


def generate(rng):
    for people, count, minutes in ((2, 8, 720), (3, 12, 720), (4, 20, 360), (8, 50, 240), (10, 120, 60), (1, 60, 480)):
        who = world.ids(rng, people)
        yield {
            "card_movements": [
                [i, rng.choice(who), world.money(rng, -8, 12) or 1, world.moment(rng, 5, minutes=minutes)]
                for i in world.ids(rng, count)
            ]
        }
