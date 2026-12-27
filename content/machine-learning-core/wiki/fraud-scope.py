"""What to ask before designing Paywren's check, and what to leave out."""

from visuals import column, records, still

still(
    "Settle who pays for a mistake, how fast, and which answers there are; then what is left out.",
    column(
        records(
            ["ask", "Paywren"],
            [
                ["who pays?", "Paywren"],
                ["how fast?", "100 ms"],
                ["answers?", "accept/question/refuse"],
                ["a person?", "none in 100 ms"],
            ],
        ),
        title="Ask first",
    ),
    column(
        records(
            ["left out", "why"],
            [
                ["refunds", "no card is stolen"],
                ["stolen accounts", "checked at login"],
                ["bank transfers", "other labels"],
            ],
        ),
        title="Say these are out",
    ),
)
