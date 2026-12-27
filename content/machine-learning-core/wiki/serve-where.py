"""When a model answers, and where it runs: ahead of time, on request or on the device."""

from visuals import column, records, still

RENTERS, TOOLS, REQUESTS, PHOTOS = 500_000, 60_000, 10_400, 10_000
assert RENTERS * TOOLS == 30_000_000_000 and RENTERS * TOOLS // REQUESTS > 2_800_000  # pairs against a day's requests

still(
    "Borrowbench runs models three ways. The input and when the answer is needed decide, and each way gives something up.",
    column(
        records(
            ["way", "for"],
            [["ahead of time", "day's photos"], ["on request", "rental check"], ["on the device", "photo on phone"]],
            focus="for",
        ),
        title="Where each runs",
    ),
    column(
        records(
            ["way", "gives up"],
            [["ahead of time", "newer facts"], ["on request", "time: 50 ms"], ["on the device", "size, fast updates"]],
            focus="gives up",
        ),
        title="What it costs",
    ),
)
