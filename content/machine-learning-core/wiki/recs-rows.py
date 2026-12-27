"""One row of the ranking model's data: a video shown on a home page, with what was known when it was shown and what
happened after. Dalia and Sourdough, step by step."""

from visuals import column, records, still

HOME_PAGES, PLACES = 40_000_000, 20
assert HOME_PAGES * PLACES == 800_000_000  # rows a day, one for each video shown

still(
    "A row is a video shown: the features of that moment and what happened after. 800 million a day.",
    column(
        records(
            ["features", "Dalia, sourdough"],
            [
                ["last 50 videos", "cooking, football"],
                ["the video", "11 min, 2 days"],
                ["the moment", "20:14, phone, 3rd"],
            ],
        ),
        title="Features",
    ),
    column(
        records(
            ["after", "label"],
            [
                ["a click", "yes, 20:14"],
                ["minutes watched", "9 of 11"],
                ["“worth your time?”", "not asked"],
            ],
            now=2,
        ),
        title="Labels",
    ),
)
