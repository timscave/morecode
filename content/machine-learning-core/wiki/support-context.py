"""What the model reads on the first turn of one of Kettlebay's conversations, in tokens, by part. The sizes are
assumptions; a later turn also reads the earlier turns."""

from visuals import bars, column, still

PARTS = [
    ("instructions", 1_500, "file"),
    ("tools", 500, "server"),
    ("orders", 400, "database"),
    ("4 help chunks", 1_200, "table"),
    ("the message", 50, "phone"),
]
assert sum(n for _, n, _ in PARTS) == 3_650 and PARTS[0][1] + PARTS[1][1] == 2_000  # the start, the same in every chat

still(
    "Assumed: turn 1 reads 3,650 tokens; the first 2,000, instructions and tools, are in every chat.",
    column(bars(*[(name, n, f"{n:,}", icon, "now" if name == "orders" else None) for name, n, icon in PARTS]), title="Turn 1, in tokens"),
)
