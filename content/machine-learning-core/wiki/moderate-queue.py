"""Pebblepost's review queue, ordered by expected harm: views to come × chance × severity. Four waiting posts."""

from visuals import column, records, still

# Assumed: views to come (another model's guess), the chance from the harm's model, and a severity the policy team
# sets for each harm.
WAITING = [
    ("spam", 800, 0.9, 1),  # arrived first
    ("threat", 200, 0.3, 50),
    ("7746 scam", 3_000, 0.62, 4),
    ("harassment", 5_000, 0.6, 3),  # arrived last
]


def harm(views, chance, severity):
    return round(views * chance * severity)


ORDER = sorted(WAITING, key=lambda w: -harm(*w[1:]))
assert [harm(*w[1:]) for w in ORDER] == [9_000, 7_440, 3_000, 720]
assert [w[0] for w in ORDER] == ["harassment", "7746 scam", "threat", "spam"]  # first in, first out is the reverse

still(
    "Harassment seen by 5,000 more comes first, post 7746 second; first in, first out would take spam.",
    column(
        records(
            ["post", "product", "harm"],
            [[name, f"{views:,}×{chance}×{sev}", f"{harm(views, chance, sev):,}"] for name, views, chance, sev in ORDER],
            focus="harm",
            now=1,
        ),
        title="Views to come × chance × severity",
    ),
)
