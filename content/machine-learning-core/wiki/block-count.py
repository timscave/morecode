"""Leafline's model, counted from its sizes (all assumed): a vocabulary of 32,000, vectors of
d = 2,048, 24 layers, 16 heads of 128, a feed-forward layer 2,048 → 8,192 → 2,048 with no biases,
two RMSNorm gains of 2,048 in each layer and one at the end, rotary positions (no table), and
the embedding table used again for the scores of the next token."""

from visuals import bars, column, still

VOCABULARY, D, LAYERS, HEADS, HEAD, FF = 32_000, 2_048, 24, 16, 128, 8_192
assert HEADS * HEAD == D and FF == 4 * D

EMBEDDING = VOCABULARY * D  # one row of 2,048 for each token
ATTENTION = 4 * D * D  # W_Q, W_K, W_V and the output matrix W_O, each 2,048 × 2,048
FEED_FORWARD = 2 * D * FF  # 2,048 × 8,192 in, 8,192 × 2,048 out: 8 d²
NORMS = 2 * D  # two gains in each layer
LAYER = ATTENTION + FEED_FORWARD + NORMS
TOTAL = EMBEDDING + LAYERS * LAYER + D  # and the last norm

assert EMBEDDING == 65_536_000 and ATTENTION == 16_777_216 and FEED_FORWARD == 33_554_432
assert LAYER == 50_335_744 and TOTAL == 1_273_595_904
assert round(FEED_FORWARD / LAYER, 3) == 0.667  # two thirds of a layer
assert round(LAYERS * FEED_FORWARD / TOTAL, 2) == 0.63 and round(LAYERS * ATTENTION / TOTAL, 2) == 0.32
assert round(EMBEDDING / TOTAL, 3) == 0.051 and round((LAYERS * NORMS + D) / TOTAL, 5) == 0.00008


def millions(n):
    return round(n / 1e6, 1)


still(
    "Leafline's model, 1.27 billion parameters: feed-forward 805.3 M (63%), attention 402.7 M, the embedding table 65.5 M, norms 0.1 M.",
    column(
        bars(
            ("feed-forward, 24 layers", millions(LAYERS * FEED_FORWARD), "805.3 M", None, "now"),
            ("attention, 24 layers", millions(LAYERS * ATTENTION), "402.7 M"),
            ("embedding table", millions(EMBEDDING), "65.5 M"),
            ("norms", millions(LAYERS * NORMS + D), "0.1 M"),
        ),
        title="Parameters, in millions",
        note="assumed sizes, counted",
    ),
)
