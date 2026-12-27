"""Pebblepost's model: what it reads of a post, and one head for each harm, with the chances it gives post 7746."""

from visuals import column, records, still

HEADS = [("spam", 0.20), ("scam", 0.62), ("harassment", 0.01), ("threat", 0.00), ("violence", 0.00)]
assert max(HEADS, key=lambda h: h[1])[0] == "scam"

still(
    "One network reads the text, the photo and the account; a head for each harm gives its own chance.",
    column(
        records(
            ["reads", "with"],
            [["the text", "a language model"], ["the photo", "a CNN, pretrained"], ["the account", "age, removals"]],
        ),
        title="What it reads",
    ),
    column(
        records(
            ["head", "post 7746"],
            [[name, f"{c:.2f}"] for name, c in HEADS],
            focus="post 7746",
            now=1,
        ),
        title="A chance for each harm",
    ),
)
