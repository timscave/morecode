"""A base model continues text. What comes after a question depends on what text usually follows such
a question, and the model was never taught to answer or to stop. The shares are made up, to show
what to expect, not measured on a model: each column adds up to 100% of its own prompt's
continuations, on a scale of 0 to 100%."""

from visuals import bars, column, still

ALONE = [("another question", 52), ("a list of topics", 20), ("an answer", 18), ("something else", 10)]
LAYOUT = [("an answer, then another question", 55), ("an answer, then it stops", 35), ("something else", 10)]
assert sum(share for _, share in ALONE) == sum(share for _, share in LAYOUT) == 100
assert all(len(name) <= 48 for name, _ in ALONE + LAYOUT)

still(
    "Made-up shares of what a base model writes next. After the question alone, an answer: 18%. After a question-and-answer layout, an answer: 90%, but it stops in 35%.",
    column(
        bars(*[(name, share, f"{share}%") for name, share in ALONE]),
        title="After “Why are my courgettes wilting?”",
        note="made up",
    ),
    column(
        bars(*[(name, share, f"{share}%") for name, share in LAYOUT]),
        title="After “Question: … Answer:”",
        note="made up",
    ),
)
