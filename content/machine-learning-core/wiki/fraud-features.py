"""Payment P-58213 as the model sees it, and where each of its numbers comes from."""

from visuals import column, records, still

USUAL, AMOUNT = 42, 84  # euros: the card's usual amount over 90 days, and this payment
assert AMOUNT / USUAL == 2  # one doubling

still(
    "P-58213 is four numbers: one a night old, one a second old. The label comes weeks later.",
    column(
        records(
            ["feature", "P-58213"],
            [["doublings", "1"], ["last 10 min", "1"], ["new device", "yes"], ["other country", "no"], ["fraud?", "not yet known"]],
            focus="P-58213",
            now=4,
        ),
        title="One payment",
    ),
    column(
        records(
            ["feature", "from"],
            [["doublings", "a nightly job"], ["last 10 min", "a stream job"], ["new device", "the payment"], ["other country", "the payment"], ["fraud?", "a dispute"]],
            focus="from",
        ),
        title="Where it comes from",
    ),
)
