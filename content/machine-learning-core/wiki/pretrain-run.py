"""What training Leafline's model would need, from its size. Assumed: 20 tokens for each parameter (one
paper's result for its setting), an operation count of 6 × parameters × tokens, and a GPU that does
100 TFLOP/s at its peak, of which 40% is in use (the same GPU as in the lesson on making LLMs fast).
The days are for GPUs that all stay at that 40%, with no time lost between them."""

from visuals import bars, column, records, still

PARAMETERS = 1_273_595_904
TOKENS_PER_PARAMETER = 20
PEAK, SHARE = 100e12, 0.40  # assumed: operations a second at 16 bits, and the share of it in use
DAY = 86_400

tokens = TOKENS_PER_PARAMETER * PARAMETERS
operations = 6 * PARAMETERS * tokens
speed = PEAK * SHARE
seconds = operations / speed
days = seconds / DAY

assert tokens == 25_471_918_080 and round(tokens / 1e9, 2) == 25.47
assert round(operations / 1e20, 3) == 1.946  # 6 × 1.2736e9 × 25.47e9 from the printed numbers: 1.946e20
assert round(6 * 1.2736e9 * 25.47e9 / 1e20, 3) == 1.946
assert speed == 40e12
assert round(seconds / 1e6, 3) == 4.866
assert round(days, 1) == 56.3 and round(seconds / DAY, 2) == 56.32
DAYS = {n: days / n for n in (1, 8, 64)}
assert [round(DAYS[n], 2) for n in (1, 8, 64)] == [56.32, 7.04, 0.88]
assert round(DAYS[64] * 24) == 21  # hours

# Leafline's own 600 answers of 200 tokens, against the tokens needed.
OWN = 600 * 200
assert OWN == 120_000 and round(100 * OWN / tokens, 4) == 0.0005  # per cent

still(
    "First: 25.47 billion tokens and 1.946 × 10²⁰ operations, at 40 TFLOP/s, make 56.3 GPU-days. Second: those days shared by 1, 8 or 64 GPUs.",
    column(
        records(
            ["worked out", "number"],
            [
                ["tokens", "25.47 billion"],
                ["operations", "1.946 × 10²⁰"],
                ["one GPU, in use", "40 TFLOP/s"],
                ["GPU-days", "56.3"],
            ],
            focus="number",
        ),
        title="From 1,273,595,904 parameters",
        note="assumed: 20 tokens each, 40% of 100 TFLOP/s",
    ),
    column(
        bars(("1 GPU", DAYS[1], "56.3 days"), ("8 GPUs", DAYS[8], "7.0 days"), ("64 GPUs", DAYS[64], "0.88 days")),
        title="Days of training",
        note="if every GPU stays at 40%",
    ),
)
