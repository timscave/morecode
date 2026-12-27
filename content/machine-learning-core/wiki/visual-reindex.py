"""A new embedding model: every stored vector has to be computed again, a second index built beside the first, and
searches moved over in steps, with the old index kept to go back to. The rates are assumptions."""

from visuals import column, records, still

IMAGES, GPUS, A_SECOND = 50_000_000, 4, 1_000  # assumed: each GPU embeds 1,000 images a second, reading included
HOURS = IMAGES / (GPUS * A_SECOND) / 3600
BUILD = 1  # hours to build the new index (assumed)
NEW_A_DAY = 50_000  # new images a day (assumed)
assert round(HOURS, 1) == 3.5
MEANWHILE = NEW_A_DAY * (round(HOURS, 1) + BUILD) / 24  # from the 3.5 h shown, plus the hour to build
assert round(MEANWHILE, -2) == 9_400  # images added while the new index is made, embedded by both models
INDEX_GB = 3.6  # visual-bytes.py: 64-byte codes and 8-byte ids

still(
    "Assumed: 3.5 h to embed 50 million images on 4 GPUs, and two indexes of 3.6 GB while both run.",
    column(
        records(
            ["step", "takes"],
            [
                ["embed 50M again", f"{HOURS:.1f} h on {GPUS} GPUs"],
                ["build the index", f"{BUILD} h"],
                [f"{round(MEANWHILE, -2):,.0f} new images", "embedded twice"],
                ["both indexes", f"2 × {INDEX_GB} GB"],
                ["5% of searches", "an A/B test"],
                ["all searches", "old kept 7 days"],
            ],
            now=3,
        ),
        title="Moving to a new model",
    ),
)
