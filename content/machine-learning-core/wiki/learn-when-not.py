"""Three questions where a model is not the answer: a rule is enough, there is no data, nobody acts."""

from visuals import column, records, still

CASES = [
    ("A rule is exact", "price a typo?", "a rule"),
    ("No examples", "e-cargo price?", "collect sales"),
    ("Nobody acts", "tomorrow's views", "nothing"),
]
still(
    "A model is the wrong tool when a rule is exact, no examples exist, or nobody would act on it.",
    column(records(["why", "Cranklet asks"], [[why, ask] for why, ask, _ in CASES]), title="The question"),
    column(records(["why", "instead"], [[why, instead] for why, _, instead in CASES]), title="What to do"),
)
