"""A wrong answer, traced: the answer was not in any document, not among the chunks found, or
found and not used. Three questions, one checked after another, each with its own fix. The counts
are assumed."""

from visuals import column, records, still

WRONG = {"not there": 4, "not found": 9, "not used": 5}  # of the 120 test questions, assumed
assert sum(WRONG.values()) == 18

still(
    "Assumed: 18 of Tidewell's 120 test questions got a wrong answer. Is the answer in a document? Among the 5 chunks found? In what the model wrote? The first no names the cause.",
    column(
        records(
            ["cause", "in docs", "found", "wrong"],
            [["not there", "no", "–", WRONG["not there"]], ["not found", "yes", "no", WRONG["not found"]], ["not used", "yes", "yes", WRONG["not used"]]],
            focus="wrong",
        ),
        title="Three checks",
    ),
    column(
        records(
            ["cause", "what to change"],
            [["not there", "add it, or “not known”"], ["not found", "words, chunks, reranker"], ["not used", "prompt, fewer chunks"]],
            focus="what to change",
        ),
        title="Where the fix is",
    ),
)
