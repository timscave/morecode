"""Prompt, retrieval or fine-tuning. First column: a rule of thumb, not a measurement: what to try
first for what is wrong. Second column: the four variants Leafline would compare, all scored on the
same 100 questions kept apart from the 500 answers that tune the model (its 600 gardeners' answers
split 500 and 100)."""

from visuals import column, records, still

TRY = [
    ["tone is off", "prompt, then tune"],
    ["facts change", "retrieval"],
    ["short rules", "in the prompt"],
    ["exact format", "tune, or check"],
]
VARIANTS = [
    ["prompt only", "no", "no"],
    ["retrieval", "no", "yes"],
    ["tuned", "yes", "no"],
    ["tuned + retrieval", "yes", "yes"],
]
assert all(len(a) + len(b) <= 36 for a, b in TRY)
assert all(len(a) + len(b) + len(c) + 2 <= 36 for a, b, c in VARIANTS)
assert 500 + 100 == 600

still(
    "First: a rule of thumb for what to try first. Second: Leafline's four variants, scored on the same 100 questions kept apart from the 500 answers that tune.",
    column(records(["what is wrong", "try first"], TRY, focus="try first"), title="A rule of thumb"),
    column(records(["variant", "tuned", "notes"], VARIANTS, focus="variant"), title="Four variants, one test"),
)
