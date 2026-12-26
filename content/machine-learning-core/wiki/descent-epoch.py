"""Epoch, batch and step, counted: an epoch is one pass over the data, and the last batch may be short."""

import math

from visuals import column, records, still

# (bikes in the data, bikes in a step)
CASES = [(60, 60), (60, 32), (60, 1), (6_000, 32)]
rows = []
for bikes, batch in CASES:
    steps = math.ceil(bikes / batch)
    last = bikes - (steps - 1) * batch
    rows.append([f"{bikes:,}", str(batch), str(steps), str(last)])
assert rows == [["60", "60", "1", "60"], ["60", "32", "2", "28"], ["60", "1", "60", "1"], ["6,000", "32", "188", "16"]]
assert 187 * 32 + 16 == 6_000

still(
    "An epoch is one pass over all the bikes. At 32 a step, 60 bikes take 2 steps, the second with 28. A day's 6,000 sales take 187 full steps and one of 16: 188.",
    column(records(["bikes", "a step", "steps", "last step"], rows, focus="steps", now=[1, 3]), title="Steps in one epoch"),
)
