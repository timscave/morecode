"""What to ask before designing Kettlebay's assistant, and what to leave out. The numbers are assumptions."""

from visuals import column, records, still

DAY = 8_000  # conversations a day, on the site and in the app
ORDER, HELP, OTHER = 6, 3, 1  # in 10: about an order, answered by the help pages, the rest
assert ORDER + HELP + OTHER == 10 and (DAY * ORDER // 10, DAY * HELP // 10) == (4_800, 2_400)

still(
    "Assumed: 8,000 chats a day, 6 in 10 about an order, 3 in 10 in the help pages, €4 a person.",
    column(
        records(
            ["ask", "Kettlebay"],
            [
                ["from where?", "site and app"],
                ["how many?", f"{DAY:,} a day"],
                ["an order?", f"{ORDER} in 10"],
                ["help pages?", f"{HELP} in 10"],
                ["a person?", "€4 a chat"],
            ],
        ),
        title="Ask first",
    ),
    column(
        records(
            ["left out", "why"],
            [
                ["email", "later, same parts"],
                ["phone", "voice, its own"],
                ["selling", "another goal"],
            ],
        ),
        title="Say these are out",
    ),
)
