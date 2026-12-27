"""What each outcome of one of Kettlebay's conversations costs, and what is measured before and after it ships. The
costs are assumptions."""

from visuals import column, records, still

# Kettlebay's assumed conversation, as first built: 4 turns. A turn reads the start (instructions 1,500 and tools
# 500), the customer's orders 400, 4 help chunks of 300 and the message 50, and every earlier turn whole (its chunks,
# message and answer: 1,500), and writes an answer of 250. Assumed prices, in euros a million tokens: 3 read, 15 written.
START, ORDERS, CHUNKS, MESSAGE, ANSWER, TURNS = 2_000, 400, 1_200, 50, 250, 4
READ, WRITTEN = 3, 15
read = sum(START + ORDERS + CHUNKS + MESSAGE + (t - 1) * (CHUNKS + MESSAGE + ANSWER) for t in range(1, TURNS + 1))
cents = (read * READ + TURNS * ANSWER * WRITTEN) / 10_000
assert (read, round(cents, 2)) == (23_600, 8.58)

PERSON, WRONG = 4, 10  # assumed euros: a person's conversation; a wrong answer (a second contact, a customer less sure)

still(
    "Assumed: 8.58¢ of tokens a chat, €4 for a person, €10 for a wrong answer that is believed.",
    column(
        records(
            ["outcome", "costs"],
            [
                ["answered, right", f"{cents:.2f}¢ of tokens"],
                ["handed over", f"+ €{PERSON}, a person"],
                ["answered, wrong", f"+ €{WRONG}"],
                ["refund not due", "its amount"],
            ],
            focus="costs",
            now=2,
        ),
        title="One conversation",
    ),
    column(
        records(
            ["when", "measured"],
            [
                ["before", "300 test chats"],
                ["once used", "people read 200"],
                ["", "hand-overs, solved"],
                ["", "refunds, cost"],
            ],
        ),
        title="Measured",
    ),
)
