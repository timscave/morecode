"""The kind of data classical models are good at: a table with one row for each Potlark subscriber,
columns of numbers and of names, and a yes or no to predict."""

from visuals import column, records, still

COLS = ["box", "weeks away", "stars", "cancel"]
ROWS = [  # subscribers 4012 to 4015
    ["Veggie", "0", "4.6", "no"],
    ["Classic", "3", "3.1", "yes"],
    ["Quick", "1", "4.2", "no"],
    ["Classic", "6", "2.4", "?"],
]
assert len(ROWS[0]) == len(COLS)

still(
    "One row for each subscriber: names such as the box, numbers such as the weeks since the last box, and the answer, not known yet for the last one.",
    column(records(COLS, ROWS, focus="cancel", now=3), title="4 of 200,000 subscribers"),
)
