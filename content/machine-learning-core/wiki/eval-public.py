"""Public benchmarks: how to look at one, and one published check of a benchmark's own questions. The
numbers are the paper's, from its abstract, and no model is named or ranked."""

from visuals import column, records, still

LOOK = [
    ["asks", "read 20 questions"],
    ["scored by", "a key, or a model"],
    ["public?", "maybe in training"],
    ["like ours?", "same texts and form"],
    ["then", "your 120 decide"],
]
CHECK = [["GSM8k", "as published"], ["GSM1k, new", "up to 8% lower"]]
for rows in (LOOK, CHECK):
    assert all(len(a) <= 10 and len(b) <= 20 for a, b in rows), rows

still(
    "A benchmark is read before it is trusted. One 2024 paper wrote new questions of the style of a public maths benchmark: some models scored up to 8% lower on them.",
    column(records(["ask", "check"], LOOK, focus="check"), title="Looking at a benchmark"),
    column(records(["questions", "accuracy"], CHECK, focus="accuracy"), title="A published check"),
)
