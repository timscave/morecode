"""Three ways to share one thing between training and serving, and what each leaves to the team."""

from visuals import column, records, still

still(
    "Each way shares one thing between training and serving. What it does not share stays yours.",
    column(
        records(
            ["way out", "shared"],
            [["one code", "the function"], ["a store", "the definition"], ["a log", "the numbers seen"]],
            focus="shared",
        ),
        title="What it shares",
    ),
    column(
        records(
            ["way out", "still yours"],
            [["one code", "history it reads"], ["a store", "its code and ages"], ["a log", "weeks of logging"]],
            focus="still yours",
        ),
        title="What stays with you",
    ),
)
