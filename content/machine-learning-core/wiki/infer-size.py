"""How big the cache of keys and values gets in Leafline's model (24 layers, 16 heads of 128
numbers, 2 bytes a number), for one answer of 1,200 tokens (1,000 of question and notes, 200 written) and for
100 written at once; and with grouped-query attention, 4 key and value heads shared by the 16
query heads (an assumed variant). All are assumptions."""

from visuals import bars, column, still

LAYERS, HEADS, HEAD, BYTES = 24, 16, 128, 2
KV_HEADS = 4  # the grouped-query variant
TOKENS = 1_000 + 200
PARAMETERS = 1_273_595_904  # counted in `block-count`


def per_token(heads):
    """A key and a value for each layer and each key-value head."""
    return 2 * LAYERS * heads * HEAD * BYTES


assert per_token(HEADS) == 196_608 and per_token(KV_HEADS) == 49_152  # bytes: 192 KiB and 48 KiB
ONE = per_token(HEADS) * TOKENS
assert ONE == 235_929_600 and round(100 * ONE / 1e9, 1) == 23.6
assert round(per_token(KV_HEADS) * TOKENS * 100 / 1e9, 1) == 5.9 and round(per_token(HEADS) * 4_096 / 1e6) == 805
WEIGHTS = PARAMETERS * BYTES
assert round(WEIGHTS / 1e9, 2) == 2.55


def gb(n):
    return round(n / 1e9, 2)


still(
    "1,200 tokens of cache take 236 MB; 100 answers at once 23.6 GB, more than 9 times the 2.55 GB of weights. With 4 shared heads, 5.9 GB.",
    column(
        bars(
            ("the weights, 16 bits", gb(WEIGHTS), "2.55 GB"),
            ("cache, 1 answer", gb(ONE), "236 MB"),
            ("cache, 100 answers", gb(100 * ONE), "23.6 GB", None, "now"),
            ("cache, 100 answers, 4 shared heads", gb(100 * per_token(KV_HEADS) * TOKENS), "5.9 GB"),
        ),
        title="Memory, in GB",
        note="1,200 tokens an answer",
    ),
)
