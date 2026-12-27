"""Checks before the model, after it and around its tools. A rule is code and does the same
whatever the model wrote; a guess is a model or a classifier that reads the text, and a text it
was not built for can get past it."""

from visuals import column, records, still

still(
    "A rule does the same whatever the model wrote. A guess can be evaded by a text it wasn't built for.",
    column(
        records(
            ["check before the model", "kind"],
            [["flag texts that give orders", "guess"], ["strip hidden characters", "rule"], ["cap the text's size", "rule"]],
            focus="kind",
        ),
        records(
            ["check after it", "kind"],
            [["links to own hosts only", "rule"], ["the answer fits its format", "rule"], ["a second model reads it", "guess"]],
            focus="kind",
        ),
        title="Before and after the model",
    ),
    column(
        records(
            ["check around a tool", "kind"],
            [["rights of the signed-in user", "rule"], ["caps: turns, tokens, time", "rule"], ["a yes: over €250, leave", "rule"], ["a log of each call", "rule"]],
            focus="kind",
        ),
        title="Around the tools",
        note="they don't read the text at all",
    ),
)
