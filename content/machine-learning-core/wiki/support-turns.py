"""What one of Kettlebay's conversations costs turn by turn, as first built, and what 8,000 of them cost a day. The
sizes and the prices are assumptions."""

from visuals import column, records, still

# Kettlebay's assumed conversation, as first built: 4 turns. A turn reads the start (instructions 1,500 and tools
# 500), the customer's orders 400, 4 help chunks of 300 and the message 50, and every earlier turn whole (its chunks,
# message and answer: 1,500), and writes an answer of 250. Assumed prices, in euros a million tokens: 3 read, 15 written.
START, ORDERS, CHUNKS, MESSAGE, ANSWER, TURNS, DAY = 2_000, 400, 1_200, 50, 250, 4, 8_000
READ, WRITTEN = 3, 15
WHOLE = CHUNKS + MESSAGE + ANSWER


def read(t):
    return START + ORDERS + CHUNKS + MESSAGE + (t - 1) * WHOLE


def cents(t):
    return (read(t) * READ + ANSWER * WRITTEN) / 10_000


rows = [[t, f"{read(t):,}", ANSWER, f"{cents(t):.2f}¢"] for t in range(1, TURNS + 1)]
total_read = sum(read(t) for t in range(1, TURNS + 1))
total = sum(cents(t) for t in range(1, TURNS + 1))
assert [read(t) for t in range(1, 5)] == [3_650, 5_150, 6_650, 8_150]
assert (total_read, round(total, 2), round(DAY * total / 100, 2)) == (23_600, 8.58, 686.40)

still(
    "Assumed €3 a million tokens read and €15 written: 8.58¢ a chat, €686.40 for a day's 8,000.",
    column(
        records(
            ["turn", "read", "written", "cost"],
            rows + [["all", f"{total_read:,}", f"{TURNS * ANSWER:,}", f"{total:.2f}¢"], ["a day", "188.8M", "8M", f"€{DAY * total / 100:.2f}"]],
            focus="read",
            now=5,
        ),
        title="One chat, as first built",
    ),
)
assert DAY * total_read == 188_800_000 and DAY * TURNS * ANSWER == 8_000_000
