"""What Clipmere knows of a new user and of a new video at minute zero, and what one place in 20 for new videos costs."""

from visuals import column, records, still

HOME_PAGES, PLACES, NEW_VIDEOS = 40_000_000, 20, 300_000
SHOWINGS = HOME_PAGES * 1  # one place on each home page
assert round(SHOWINGS / NEW_VIDEOS) == 133  # showings for each new video on its first day
LOST = 1 / PLACES * (1 - 0.6)  # assumed: a new video in that place gets 6 in 10 of the minutes of the usual video
assert round(100 * LOST) == 2

still(
    "At minute zero, what came with them. One place in 20: 133 showings each, 2% of the minutes.",
    column(
        records(
            ["new user", "new video"],
            [
                ["country, language", "channel's past"],
                ["device, hour", "title, picture"],
                ["link they came by", "length, topic"],
            ],
        ),
        title="Known at minute zero",
    ),
    column(
        records(
            ["one place in 20", "a day"],
            [
                ["showings", "40 million"],
                ["each new video", "about 133"],
                ["minutes lost", "2 in 100"],
            ],
            now=1,
        ),
        title="For videos under a day old",
    ),
)
