"""What to ask before designing Clipmere's home page, and what to leave out."""

from visuals import column, records, still

still(
    "Settle what the page is for, how many it shows and how fast; then say what is left out.",
    column(
        records(
            ["ask", "Clipmere"],
            [
                ["what is it for?", "time well spent"],
                ["how many?", "20 of 20 million"],
                ["how fast?", "200 ms"],
                ["signed out?", "yes: no history"],
            ],
        ),
        title="Ask first",
    ),
    column(
        records(
            ["left out", "why"],
            [
                ["search", "a query to match"],
                ["up next", "the video playing"],
                ["ads", "another model"],
            ],
        ),
        title="Say these are out",
    ),
)
