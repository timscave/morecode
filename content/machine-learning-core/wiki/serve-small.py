"""The photo model on an owner's phone: 25 million weights. Fewer bits, fewer weights, or a small
model taught by the large one, and what each changes."""

from visuals import column, records, still

WEIGHTS = 25_000_000
MB = 1_000_000
assert WEIGHTS * 4 / MB == 100  # 32 bits = 4 bytes each
assert WEIGHTS * 1 / MB == 25  # 8 bits = 1 byte each
assert WEIGHTS // 4 == 6_250_000 and WEIGHTS // 4 * 4 / MB == 25  # a student of a quarter of the weights, at 32 bits

LABEL_AND_LARGE = [("bent blade", "damaged", 0.95), ("scratch", "damaged", 0.60), ("clean", "clean", 0.03)]

still(
    "The photo model is 100 MB at 32 bits, and the phone allows 30. Each way gives a different smaller model.",
    column(
        records(
            ["way", "size", "faster if"],
            [
                ["32 bits", "100 MB", "baseline"],
                ["8 bits", "25 MB", "hardware helps"],
                ["half zeros", "100 MB", "zeros skipped"],
                ["distilled", "25 MB", "fewer sums"],
            ],
            focus="size",
        ),
        title="Stored on the phone, and when time falls",
    ),
    column(
        records(
            ["photo", "label", "large"],
            [[name, label, f"{p:.2f}"] for name, label, p in LABEL_AND_LARGE],
            focus="large",
        ),
        title="Targets to learn from",
    ),
)
