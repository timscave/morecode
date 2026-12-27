"""What LoRA trains and saves for Leafline's model (1,273,595,904 parameters, 24 layers, width
2,048). One 2,048 × 2,048 matrix W has 4,194,304 numbers; LoRA with rank r = 8 adds B (2,048 × 8)
and A (8 × 2,048), 32,768 numbers. The set of matrices is a choice: here the four attention
matrices of each layer (queries, keys, values, output). The state memory counts 16 bytes for each
trained parameter, as `pretrain-memory` does; the frozen weights stay at 2 bytes."""

from visuals import bars, column, still

WIDTH, LAYERS, RANK = 2_048, 24, 8
PARAMETERS = 1_273_595_904

matrix = WIDTH * WIDTH
adapter = 2 * WIDTH * RANK
assert (matrix, adapter) == (4_194_304, 32_768)
assert round(100 * adapter / matrix, 2) == 0.78

attention = LAYERS * 4 * adapter
queries_values = LAYERS * 2 * adapter  # the choice of the LoRA paper
# six matrices a layer: four attention (2,048 × 2,048) and the feed-forward's two (2,048 × 8,192):
# each of those has r × (2,048 + 8,192) = 81,920 numbers
ffn_adapter = RANK * (WIDTH + 4 * WIDTH)
assert ffn_adapter == 81_920
every = LAYERS * (4 * adapter + 2 * ffn_adapter)
assert (attention, queries_values, every) == (3_145_728, 1_572_864, 7_077_888)
share = {k: round(100 * v / PARAMETERS, 2) for k, v in dict(a=attention, q=queries_values, e=every).items()}
assert share == {"a": 0.25, "q": 0.12, "e": 0.56}

# Memory of the training state, in gigabytes.
full_state = PARAMETERS * 16 / 1e9
weights = PARAMETERS * 2 / 1e9
lora_state = attention * 16 / 1e9
assert round(full_state, 2) == 20.38 and round(weights, 2) == 2.55 and round(lora_state, 2) == 0.05
assert round(weights + lora_state, 2) == 2.60
file_mb = attention * 2 / 1e6  # the saved adapter, at 16 bits
assert round(file_mb, 1) == 6.3 and round(weights * 1000, 0) == 2547

still(
    "First: for one 2,048 × 2,048 matrix, rank 8 trains 32,768 numbers, 0.78% of its 4,194,304. Second: Leafline's training state would be 2.60 GB instead of 20.38 GB.",
    column(
        bars(
            ("one matrix W, all of it", matrix, f"{matrix:,}"),
            ("B and A, rank 8", adapter, f"{adapter:,}"),
        ),
        title="Numbers trained, one matrix",
        note="0.78%",
    ),
    column(
        bars(
            ("full fine-tuning", full_state, f"{full_state:.2f}"),
            ("LoRA, weights and state", weights + lora_state, f"{weights + lora_state:.2f}"),
        ),
        title="Gigabytes of state on a GPU",
        note="activations not counted",
    ),
)
