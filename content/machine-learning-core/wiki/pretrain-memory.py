"""The memory training needs on one GPU, for Leafline's model. The model's state, as the ZeRO paper
(2019) counts it for Adam with 16-bit training: a 16-bit copy of the weights and of the gradients,
and a 32-bit copy of the weights with Adam's two averages: 2 + 2 + 4 + 4 + 4 = 16 bytes a parameter.
The activations are assumed, from a count of what the backward pass needs of each layer: 16 vectors
of 2,048 numbers a token in a layer (the inputs of the two norms, the normed inputs of the two
matrix products, queries, keys, values, the attention output, the feed-forward layer's input before
its activation and after it), kept at 16 bits, the attention scores not kept (a fused kernel
works them out again), plus the final norm and the scores of the 32,000 tokens."""

from visuals import bars, column, still

PARAMETERS = 1_273_595_904
WIDTH, LAYERS, VOCABULARY, SEQUENCE = 2_048, 24, 32_000, 4_096
BYTES = {"weights": 2, "gradients": 2, "32-bit weights": 4, "first average": 4, "second average": 4}
assert sum(BYTES.values()) == 16

state = {name: PARAMETERS * b / 1e9 for name, b in BYTES.items()}
weights, gradients = state["weights"], state["gradients"]
optimizer = state["32-bit weights"] + state["first average"] + state["second average"]
total = weights + gradients + optimizer
assert [round(v, 2) for v in (weights, gradients, optimizer, total)] == [2.55, 2.55, 15.28, 20.38]
assert round(2.55 + 2.55 + 15.28, 2) == 20.38  # the printed numbers add up to the printed total
assert PARAMETERS * 16 == 20_377_534_464

# Activations: numbers kept for each token.
PER_LAYER = 16 * WIDTH
TAIL = 2 * WIDTH + VOCABULARY
per_token = LAYERS * PER_LAYER + TAIL
assert (PER_LAYER, TAIL, per_token) == (32_768, 36_096, 822_528)
one = per_token * 2 * SEQUENCE / 1e9  # bytes for one sequence of 4,096 tokens at 16 bits
eight = 8 * one
assert round(one, 2) == 6.74 and round(eight, 1) == 53.9
assert round(total + eight, 1) == 74.3  # fits in an assumed 80 GB

# With recomputation: keep only the input of each layer, and keep one layer's whole count while the
# backward pass works on it, which costs one more forward pass: 8 N D operations instead of 6.
again_per_token = LAYERS * WIDTH + TAIL + PER_LAYER
assert again_per_token == 118_016
again_one = again_per_token * 2 * SEQUENCE / 1e9
again_eight = 8 * again_one
assert round(again_one, 2) == 0.97 and round(again_eight, 2) == 7.73
assert round(one / again_one, 1) == 7.0 and round(8 / 6 - 1, 2) == 0.33

still(
    "First: 16 bytes for each parameter. Second: 20.38 GB of weights, gradients and optimizer, and activations that grow with the batch: 6.74 GB for 1 sequence, 53.9 for 8.",
    column(
        bars(*[(name, b, f"{b}") for name, b in BYTES.items()]),
        title="Bytes for each parameter",
        note="its own scale",
    ),
    column(
        bars(
            ("weights", weights, f"{weights:.2f}"),
            ("gradients", gradients, f"{gradients:.2f}"),
            ("optimizer", optimizer, f"{optimizer:.2f}"),
            ("1 × 4,096 tokens", one, f"{one:.2f}"),
            ("8 × 4,096 tokens", eight, f"{eight:.1f}"),
            ("8 × 4,096, redone", again_eight, f"{again_eight:.2f}"),
        ),
        title="Gigabytes on one GPU",
        note="the last three: activations",
    ),
)
