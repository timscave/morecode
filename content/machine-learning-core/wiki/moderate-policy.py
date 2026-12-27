"""Three ways to act on Pebblepost's policies: a rule or a list, a language model that reads the policy, and a trained
model; how soon each is ready, what a post costs and how each is checked. The costs are assumptions."""

from visuals import column, records, still

POSTS = 20_000_000
LLM, TRAINED = 0.001, 0.00002  # euros a post (assumed)
assert round(POSTS * LLM) == 20_000 and round(POSTS * TRAINED) == 400  # euros a day, on every post

still(
    "A rule ships in minutes, a model reading the policy in hours, a trained model in days or weeks.",
    column(
        records(
            ["way", "ready in", "a post"],
            [["rule, list", "minutes", "near €0"], ["LLM, policy", "hours", "€0.001"], ["trained", "days, weeks", "€0.00002"]],
            now=1,
        ),
        title="How soon, and what a post costs",
    ),
    column(
        records(
            ["way", "checked on"],
            [["rule, list", "last week's posts"], ["LLM, policy", "500 labelled posts"], ["trained", "a labelled sample"]],
            now=1,
        ),
        title="How each is checked",
    ),
)
