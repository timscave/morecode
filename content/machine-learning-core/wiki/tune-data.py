"""What one example holds at each stage of making a model answer, and how many Leafline would have.
The sizes are assumed, except the 600 answers its gardeners wrote and the tokens of the pretraining
lesson. Each column has its own row names."""

from visuals import column, records, still

HOLDS = [
    ["pretraining", "a text"],
    ["instruction", "question + answer"],
    ["preference", "question + 2 answers"],
    ["checkable", "question + a check"],
]
LEAFLINE = [
    ["pretraining", "25.47B tokens"],
    ["instruction", "600 answers"],
    ["preference", "2,000 pairs"],
    ["checkable", "600 questions"],
]
assert all(len(a) + len(b) + 1 <= 36 for a, b in HOLDS + LEAFLINE)

still(
    "First: what one example holds at each stage. Second: how many Leafline would have; all but the 600 answers are assumed.",
    column(records(["stage", "one example holds"], HOLDS, focus="one example holds"), title="What an example holds"),
    column(records(["stage", "Leafline's"], LEAFLINE, focus="Leafline's"), title="How many, for Leafline"),
)
