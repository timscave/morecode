"""A ranking retrained every day on its own logs. 12 drills near a renter, each with a true chance of being booked when it
is shown (assumed). Seven days of an old ranking, which showed only the first six, are the first logs. Each day the search
ranking shows the 3 drills with the best booking rate in the logs to each of 1,000 searches; with random answers, 5 searches
in 100 show 3 drills picked at random instead, marked as random in the log."""

import random

from visuals import line, plot, point, step

P = [0.07, 0.05, 0.04, 0.06, 0.09, 0.03, 0.08, 0.12, 0.05, 0.07, 0.04, 0.06]  # booked when shown, assumed
SEARCHES, DAYS, SHOWN = 1000, 40, 3
BEST = sorted(range(12), key=lambda i: -P[i])[:SHOWN]  # drills 8, 5 and 7, counting from 1
OPT = 1000 * sum(P[i] for i in BEST)  # bookings of 1,000 searches if the best 3 were always shown


def run(seed, random_share):
    """Bookings per 1,000 searches, worked out from the true chances, for each day; and the first day the best drill was shown."""
    rng = random.Random(seed)
    shows, books = [0] * 12, [0] * 12
    for i in range(6):  # a week of the old ranking: it showed 3 of the first 6 drills to each search
        shows[i] = 3500
        books[i] = rng.binomialvariate(3500, P[i])
    gain, first = [], None
    for day in range(1, DAYS + 1):
        rate = {i: books[i] / shows[i] for i in range(12) if shows[i]}
        top = sorted(rate, key=lambda i: (-rate[i], i))[:SHOWN]
        today = [0] * 12
        random_searches = rng.binomialvariate(SEARCHES, random_share)
        for i in top:
            today[i] += SEARCHES - random_searches
        for _ in range(random_searches):
            for i in rng.sample(range(12), SHOWN):
                today[i] += 1
        for i in range(12):
            shows[i] += today[i]
            books[i] += rng.binomialvariate(today[i], P[i])
        gain.append(sum(today[i] * P[i] for i in range(12)))
        if first is None and BEST[0] in top:
            first = day
    return gain, first


SEED = 9
greedy, mixed = run(SEED, 0.0), run(SEED, 0.05)
assert round(OPT) == 290 and round(greedy[0][-1]) == 220 and round(mixed[0][-1]) == 286 and mixed[1] == 3, (greedy[0][-1], mixed[0][-1], mixed[1])
# Over 100 other samples (seeds 100 to 199), drill 8 (booked 12 times in 100) is never in the 3 shown with no random answers, and with
# 5% random ones it is shown by day 2 to 10 in 100 of 100 (day 2 in the middle), and day 40 gives 285 on average against 220.
many = [(run(s, 0.0), run(s, 0.05)) for s in range(100, 200)]
found = sorted(m[1] for _, m in many if m[1] is not None)
assert sum(g[1] is None for g, _ in many) == 100 and len(found) == 100 and (found[0], found[50], found[-1]) == (2, 2, 10)
assert round(sum(m[0][-1] for _, m in many) / 100) == 285 and round(sum(g[0][-1] for g, _ in many) / 100) == 220
RANDOM = 1000 * SHOWN * sum(P) / 12  # bookings of 1,000 searches that 3 drills picked at random give
assert round(RANDOM) == 190 and round(0.05 * (OPT - RANDOM)) == 5  # what the random answers cost: 5 in 100 searches book 190 and not 290


def picture(upto, with_random=False, start=False):
    lines = [line([(0, OPT), (DAYS - 10, OPT)], dashed=True)]
    lines.append(line([(d, greedy[0][d - 1]) for d in range(1, (4 if start else DAYS) + 1)], name="learned", mark="now"))
    if with_random:
        lines.append(line([(d, mixed[0][d - 1]) for d in range(1, upto + 1)], name="5% random"))
    return plot(("day", 0, DAYS), ("bookings per 1,000", 150, 300), lines=lines)


step(
    "Days 1 to 4. The old ranking showed 6 of 12 drills; the best 3 it knows book 220 (dashed: 290).",
    picture(0, start=True),
)
step(
    "It learns from what it showed, so the same 3 stay: 220 on day 40. Drills 7 and 8 have no rate.",
    picture(0),
)
step(
    f"With 5 searches in 100 shown 3 drills at random, drill 8 appears on day {mixed[1]}; day 40: {mixed[0][-1]:.0f}.",
    picture(DAYS, with_random=True),
)
