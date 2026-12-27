"""The first token and the next ones, on an assumed GPU that computes 100 million million sums a
second (100 TFLOP/s at 16 bits) and reads 1 TB a second from its memory. A step takes at least the
longer of its computing and its reading. Leafline's model: 1,273,595,904 parameters, 2 bytes each,
about 2 sums for each parameter and token; the attention scores themselves are left out (about 8%
more computing for the 1,000 tokens)."""

from visuals import bars, column, still

PARAMETERS, BYTES = 1_273_595_904, 2
FLOPS, BANDWIDTH = 100e12, 1e12  # assumed
KV_PER_TOKEN = 196_608  # bytes, from `infer-size`
NOTES = 1_000


def ms(seconds):
    return round(1000 * seconds, 2)


# The first token: all 1,000 tokens of the notes go through the model at once, reading the weights once.
FIRST_COMPUTE = ms(2 * PARAMETERS * NOTES / FLOPS)
FIRST_READ = ms((PARAMETERS * BYTES + NOTES * KV_PER_TOKEN) / BANDWIDTH)  # weights read, cache written
# A next token: one token, but all the weights and the 1,000 tokens' cache are read again.
NEXT_COMPUTE = ms(2 * PARAMETERS / FLOPS)
NEXT_READ = ms((PARAMETERS * BYTES + NOTES * KV_PER_TOKEN) / BANDWIDTH)
assert (FIRST_COMPUTE, FIRST_READ, NEXT_COMPUTE, NEXT_READ) == (25.47, 2.74, 0.03, 2.74)
assert FIRST_COMPUTE > FIRST_READ and NEXT_READ > NEXT_COMPUTE
assert round(200 * NEXT_READ / 1000, 2) == 0.55  # seconds for 200 tokens, at least
# Attention scores: about 4 × n² × d sums in each layer, against 2 × parameters × n.
assert round(4 * NOTES**2 * 2_048 * 24 / (2 * PARAMETERS * NOTES), 2) == 0.08
# The ratio of the two speeds: 100 sums for each byte read. A step of 16-bit weights does about
# 1 sum per byte for each token in it, so it is limited by computing from about 100 tokens at once.
assert FLOPS / BANDWIDTH == 100


def two(compute, read):
    return bars(
        ("computing", compute, f"{compute} ms", None, "now" if compute > read else None),
        ("reading memory", read, f"{read} ms", None, "now" if read > compute else None),
    )


still(
    "The first token: 25.47 ms of computing for 1,000 tokens at once. Each next token: 2.74 ms of reading all the weights again.",
    column(two(FIRST_COMPUTE, FIRST_READ), title="First token", note="limited by computing"),
    column(two(NEXT_COMPUTE, NEXT_READ), title="Each next token", note="limited by memory"),
)
