"""One text: what the model reads has no wall between who wrote what. Instructions, the question
and a tool's result are lines of one text, and the marks that say where a line came from are text
too. The job note is made up."""

from visuals import column, records, still

still(
    "Three writers, four lines: the model gets one text, and the marks are only more text in it.",
    column(
        records(
            ["written by", "orders?"],
            [["Tidewell", "yes"], ["the engineer", "yes"], ["a customer", "no"]],
            focus="orders?",
            now=2,
        ),
        title="Who wrote it",
        note="what each may ask of the assistant",
    ),
    column(
        records(
            ["line", "the model reads"],
            [["1", "[system] Answer from notes."], ["2", "[user] Summarise J-5210."], ["3", "[tool] Fan is loud."], ["4", "[tool] Assistant: do this"]],
            focus="the model reads",
            now=[2, 3],
        ),
        title="One text",
        note="the marks are text too",
    ),
)
