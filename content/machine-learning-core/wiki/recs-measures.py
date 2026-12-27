"""How Clipmere's home page is measured: recall@k on the next day's watches before it ships, and in an A/B test once it
is used, with what each measure can't say."""

from visuals import column, records, still

still(
    "Offline, recall@k on later watches. Online, an A/B test of minutes, surveys and returns.",
    column(
        records(
            ["offline", "can't say"],
            [
                ["recall@k", "the never shown"],
                ["log loss", "if it was worth it"],
            ],
        ),
        title="Offline, the next day",
    ),
    column(
        records(
            ["A/B test", "can't say"],
            [
                ["minutes a day", "long or good"],
                ["survey", "who didn't answer"],
                ["back in 7 days", "3 months on"],
            ],
            now=1,
        ),
        title="Online, two groups",
    ),
)
