"""What a network keeps while it trains on a batch, and while it only predicts: the grading
network of `neural-networks`, on a batch of 1,000 apples."""

from visuals import column, records, still

SIZES = [8, 16, 16, 3]
BATCH = 1_000
params = sum(a * b + b for a, b in zip(SIZES, SIZES[1:]))
assert params == 467
# Training keeps every layer's numbers for each apple, as going back needs them.
training = sum(SIZES) * BATCH
# Predicting needs only the layer it is working out and the one before it.
predicting = max(a + b for a, b in zip(SIZES, SIZES[1:])) * BATCH
assert (training, predicting) == (43_000, 32_000)
# With 20 hidden layers of 16, training keeps them all; predicting still two at a time.
deep = [8, *[16] * 20, 3]
assert sum(deep) * BATCH == 331_000 and max(a + b for a, b in zip(deep, deep[1:])) * BATCH == 32_000

rows = [
    ["weights", f"{params}", f"{params}"],
    ["gradients", f"{params}", "0"],
    ["activations", f"{training:,}", f"{predicting:,}"],
    ["if 20 deep", f"{sum(deep) * BATCH:,}", f"{32_000:,}"],
]
still(
    "Training keeps each layer's values for all 1,000 apples; predicting keeps two layers at a time.",
    column(records(["kept", "training", "predicting"], rows, focus="training", now=3), title="A batch of 1,000 apples"),
)
