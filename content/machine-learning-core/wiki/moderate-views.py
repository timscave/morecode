"""Why Pebblepost counts views of harmful posts and not harmful posts: two misses of a day."""

from visuals import column, records, still

MISSES = [("400 spam posts", 400, 10), ("1 threat", 1, 30_000)]
VIEWS = [n * each for _, n, each in MISSES]
assert VIEWS == [4_000, 30_000] and 400 / 1 == 400 and VIEWS[1] / VIEWS[0] == 7.5

still(
    "Counted in posts, the spam is 400 times the threat; counted in views, the threat is 7.5 times the spam.",
    column(
        records(
            ["missed", "views each", "views"],
            [[name, f"{each:,}", f"{v:,}"] for (name, _, each), v in zip(MISSES, VIEWS)],
            focus="views",
            now=1,
        ),
        title="Two misses of a day",
    ),
)
