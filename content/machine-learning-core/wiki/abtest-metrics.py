"""What a test of the search ranking looks at: the model's measure, the product's, and those that
must not get worse."""

from visuals import column, records, still

still(
    "The model's measure says the ranking is worth a test, the product's decides, and the guardrails can stop it.",
    column(
        records(
            ["measure", "kind", "where"],
            [
                ["top-5 hit rate", "model's", "offline"],
                ["booking rate", "product's", "A/B"],
                ["bad rentals", "guardrail", "later"],
                ["owner cancels", "guardrail", "A/B"],
                ["search 300 ms", "guardrail", "A/B"],
            ],
            focus="kind",
            now=1,
        ),
        title="A test of the search ranking",
    ),
)
