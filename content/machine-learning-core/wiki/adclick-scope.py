"""What to ask before designing Bidnook's click model, and what to leave out."""

from visuals import column, records, still

still(
    "Settle what is paid for, which auction, how fast and how often; then say what is left out.",
    column(
        records(
            ["ask", "Bidnook"],
            [
                ["paid for?", "a click"],
                ["auction?", "2nd price, 1 place"],
                ["how fast?", "100 ms a page"],
                ["how often?", "100,000 chances/s"],
            ],
        ),
        title="Ask first",
    ),
    column(
        records(
            ["left out", "why"],
            [
                ["counting clicks", "its own design"],
                ["setting bids", "the advertiser's"],
                ["ad review", "rules and people"],
            ],
        ),
        title="Say these are out",
    ),
)
