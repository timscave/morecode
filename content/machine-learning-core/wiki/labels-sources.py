"""Where Borrowbench's labels come from: people, what users did, rules, and another model."""

from visuals import column, records, still

CLAIMS, UPHELD = 50, 10  # a day: claims filed by owners, and those the claims team upholds
assert CLAIMS // UPHELD == 5

still(
    "People uphold 10 of 50 claims a day; renters book; a rule flags a tool 14 days late; a model sees a bent blade.",
    column(
        records(
            ["source", "a label"],
            [["people", "claim upheld"], ["renters", "tool booked"], ["a rule", "14 days late"], ["a model", "bent blade seen"]],
        ),
        title="A label at Borrowbench",
    ),
    column(
        records(
            ["source", "its catch"],
            [["people", "slow, they disagree"], ["renters", "only what was shown"], ["a rule", "misses the rest"], ["a model", "its errors stay"]],
            focus="its catch",
        ),
        title="How it is wrong",
    ),
)
