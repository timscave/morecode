"""The loop where the popular gets more popular. Twenty new cooking videos on Clipmere's home page for 30 days, 3 shown
on each page. Shown by their clicks so far, the 3 that were lucky early keep the page; with 1 page in 10 showing 3 at
random, each with a known chance, the click rates of those pages pick better ones."""

import random

from visuals import column, plot, point, still

VIDEOS, DAYS, PAGES, SHOWN = 20, 30, 2000, 3  # made up: a small row of the home page
OUTSIDE = 20  # each video's views a day from search and shares, which every video gets
EXPLORE = 0.1  # 1 page in 10 shows 3 of the 20 at random: each video with a chance of 3/20 on such a page
SEED = 12  # a typical one of the seeds 0 to 99, below


def chances(seed):
    """The real chance that a viewer clicks each video when it is shown: made up, 0.02 to 0.10."""
    rng = random.Random(seed)
    return [round(rng.uniform(0.02, 0.10), 3) for _ in range(VIDEOS)]


def run(real, explore, seed):
    """Shows on the home page over 30 days, and the clicks they get. Each morning the ranking is set from the logs:
    by all clicks so far, or by the click rate on the random pages only, which is fair as each video had the same
    known chance there."""
    rng = random.Random(seed)
    clicks, shows, tried, liked, home = [0] * VIDEOS, [0] * VIDEOS, [0] * VIDEOS, [0] * VIDEOS, 0
    for _ in range(DAYS):
        for j in range(VIDEOS):
            clicks[j] += sum(rng.random() < real[j] for _ in range(OUTSIDE))
        if explore:
            score = [(liked[j] / tried[j] if tried[j] else 0) + rng.random() * 1e-9 for j in range(VIDEOS)]
        else:
            score = [clicks[j] + rng.random() * 1e-3 for j in range(VIDEOS)]
        top = sorted(range(VIDEOS), key=lambda j: -score[j])[:SHOWN]
        for _ in range(PAGES):
            random_page = explore and rng.random() < EXPLORE
            for j in rng.sample(range(VIDEOS), SHOWN) if random_page else top:
                click = rng.random() < real[j]
                shows[j], clicks[j], home = shows[j] + 1, clicks[j] + click, home + click
                if random_page:
                    tried[j], liked[j] = tried[j] + 1, liked[j] + click
    return shows, round(1000 * home / (DAYS * PAGES))


REAL = chances(SEED)
BEST = set(sorted(range(VIDEOS), key=lambda j: -REAL[j])[:SHOWN])
by_clicks, clicks_a = run(REAL, False, 1000 + SEED)
exploring, clicks_b = run(REAL, True, 1000 + SEED)
best_clicks = round(1000 * sum(REAL[j] for j in BEST))


def kept(shows):
    """How many of the real best 3 are among the 3 shown most."""
    return len(BEST & set(sorted(range(VIDEOS), key=lambda j: -shows[j])[:SHOWN]))


assert (kept(by_clicks), kept(exploring)) == (1, 2)
# Over the whole catalog random pages would be too few: 40 million pages a day, 1 in 10 at random with one random
# place each, spread over 20 million videos, is 0.2 showings a day for each. So they draw from one pool, here 20 new.
assert 40_000_000 / 10 / 20_000_000 == 0.2
assert (clicks_a, clicks_b, best_clicks) == (223, 237, 263)  # clicks per 1,000 home pages, and with the best 3 always
# Over the seeds 0 to 99 (the same code with SEED changed): of the 3 shown most, 0.83 of the real best 3 on average by
# clicks and 1.96 exploring; the most shown is one of the best 3 in 29 seeds by clicks and 78 exploring; clicks per
# 1,000 home pages 227 and 254 in the middle, 282 with the best 3 always.


def share(shows):
    return [round(100 * s / sum(shows), 1) for s in shows]


still(
    "Real best 3: furthest right. By past clicks the 3 shown most hold 1 of them; at random, 2.",
    column(
        plot(
            ("chance of a click", 0.02, 0.1),
            ("share of shows (%)", 0, 40),
            points=[point(REAL[j], s, "by clicks") for j, s in enumerate(share(by_clicks))]
            + [point(REAL[j], s, "exploring") for j, s in enumerate(share(exploring))],
            groups=("by clicks", "exploring"),
        ),
        title="20 new videos, 30 days",
    ),
)
