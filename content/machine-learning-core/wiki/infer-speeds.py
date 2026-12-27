"""The first token and the next ones, on an assumed GPU that does 100 trillion operations a second
(100 TFLOP/s at 16 bits) and reads 1 TB a second from its memory. A step takes at least the
longer of its computing and its reading. Leafline's model: 1,273,595,904 parameters, 2 bytes each,
a multiply and an add for each parameter and token. All six bars are on one scale."""

from visuals import bars, column, still

PARAMETERS, BYTES = 1_273_595_904, 2
FLOPS, BANDWIDTH = 100e12, 1e12  # assumed
KV_PER_TOKEN = 196_608  # bytes, from `infer-size`
NOTES = 1_000  # the question and its notes
VOCABULARY, WIDTH, LAYERS = 32_000, 2_048, 24
ANSWERS = 100


def ms(seconds):
    return round(1000 * seconds, 2)


WEIGHTS = PARAMETERS * BYTES
CACHE = NOTES * KV_PER_TOKEN  # one answer's cache when it starts writing

# The first token: all 1,000 tokens go through the model at once, reading the weights once and
# writing their keys and values into the cache.
FIRST_COMPUTE = ms(2 * PARAMETERS * NOTES / FLOPS)
FIRST_READ = ms((WEIGHTS + CACHE) / BANDWIDTH)
assert (FIRST_COMPUTE, FIRST_READ) == (25.47, 2.74)
# What that count leaves out and counts too often: the attention scores, n² / 2 pairs with the mask,
# a multiply and an add for each of d numbers, for the scores and again for the values; and the
# table's scoring of the next token, which only the last place needs, not all 1,000.
SCORES = 2 * 2 * (NOTES**2 / 2) * WIDTH * LAYERS
TABLE_TOO_OFTEN = 2 * VOCABULARY * WIDTH * (NOTES - 1)
assert round(SCORES / (2 * PARAMETERS * NOTES), 2) == 0.04
assert round(TABLE_TOO_OFTEN / (2 * PARAMETERS * NOTES), 2) == 0.05
FIRST_BETTER = ms((2 * PARAMETERS * NOTES + SCORES - TABLE_TOO_OFTEN) / FLOPS)
assert round(FIRST_BETTER) == 25 and round(FIRST_COMPUTE) == 25  # so "about 25 ms" either way

# A next token: one token's computing, but all the weights and its 1,000 tokens' cache are read again.
NEXT_COMPUTE = ms(2 * PARAMETERS / FLOPS)
NEXT_READ = ms((WEIGHTS + CACHE) / BANDWIDTH)
assert (NEXT_COMPUTE, NEXT_READ) == (0.03, 2.74)
assert round(200 * NEXT_READ / 1000, 2) == 0.55  # seconds for 200 tokens, at least

# The condition. A pass of n tokens computes 2 × parameters × n and reads the weights once: computing
# is the limit from n = 100 on, as this GPU computes 100 operations in the time it reads a byte.
assert FLOPS / BANDWIDTH == 100
assert all((2 * PARAMETERS * n / FLOPS >= WEIGHTS / BANDWIDTH) == (n >= 100) for n in (1, 99, 100, 1_000))
# But while writing, each answer in the batch also reads its own cache, and that takes longer than
# its computing: so reading stays the limit for any number of answers.
PER_ANSWER_COMPUTE, PER_ANSWER_READ = 2 * PARAMETERS / FLOPS, CACHE / BANDWIDTH
assert (round(PER_ANSWER_COMPUTE * 1000, 4), round(PER_ANSWER_READ * 1000, 3)) == (0.0255, 0.197)
assert PER_ANSWER_READ > PER_ANSWER_COMPUTE
BATCH_COMPUTE = ms(ANSWERS * 2 * PARAMETERS / FLOPS)
BATCH_READ = ms((WEIGHTS + ANSWERS * CACHE) / BANDWIDTH)
assert (BATCH_COMPUTE, BATCH_READ) == (2.55, 22.21)
assert round((WEIGHTS + ANSWERS * 1_200 * KV_PER_TOKEN) / BANDWIDTH * 1000, 1) == 26.1  # by their 1,200th token
# The steps of `infer-batch` are taken as equal: with 1 answer and with 3 they read this long.
assert (ms((WEIGHTS + CACHE) / BANDWIDTH), ms((WEIGHTS + 3 * CACHE) / BANDWIDTH)) == (2.74, 3.14)

ROWS = [
    ("first token: computing", FIRST_COMPUTE, "about 25 ms"),
    ("first token: reading, and writing the cache", FIRST_READ, f"{FIRST_READ} ms"),
    ("each next token: computing", NEXT_COMPUTE, f"{NEXT_COMPUTE} ms"),
    ("each next token: reading weights and cache", NEXT_READ, f"{NEXT_READ} ms"),
    ("100 answers' next tokens: computing", BATCH_COMPUTE, f"{BATCH_COMPUTE} ms"),
    ("100 answers' next tokens: reading", BATCH_READ, f"{BATCH_READ} ms"),
]
assert all(len(name) <= 48 and len(label) <= 16 for name, _, label in ROWS)
LIMIT = {0, 3, 5}  # the longer of each pair
assert all(ROWS[i][1] > ROWS[i ^ 1][1] for i in LIMIT)

still(
    "First token: about 25 ms of computing. Next token: 2.74 ms of reading. 100 answers at once: 22.21 ms of reading, as each reads its own cache.",
    column(bars(*[(name, value, label, None, "now" if i in LIMIT else None) for i, (name, value, label) in enumerate(ROWS)]), title="Computing and reading, on one scale"),
)
