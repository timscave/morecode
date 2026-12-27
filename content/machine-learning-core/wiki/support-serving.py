"""How long one turn of Kettlebay's assistant takes, in seconds: the program's lookups, the model's first words, and
the rest of the answer, streamed as it is written. The times are assumptions."""

from visuals import bars, column, still

ANSWER, PER_SECOND = 250, 60  # tokens written, and how many a second
PARTS = [("orders, search", 0.3, "database"), ("first words", 0.9, "server"), ("the rest", round(ANSWER / PER_SECOND, 1), "phone")]
assert PARTS[2][1] == 4.2 and round(PARTS[0][1] + PARTS[1][1], 1) == 1.2 and round(sum(p[1] for p in PARTS), 1) == 5.4

still(
    "Assumed: the first words come after 1.2 seconds; the rest of the answer takes 4.2 seconds more.",
    column(bars(*[(name, sec, f"{sec} s", icon, "now" if name == "first words" else None) for name, sec, icon in PARTS]), title="One turn"),
)
