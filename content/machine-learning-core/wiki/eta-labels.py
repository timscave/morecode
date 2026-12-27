"""Five orders of Friday evening and what each gives as a label: when the clock starts and stops, and which orders
never arrive."""

from visuals import column, records, still


def minutes(start, stop):
    (h1, m1), (h2, m2) = (map(int, t.split(":")) for t in (start, stop))
    return h2 * 60 + m2 - h1 * 60 - m1


assert minutes("19:02", "19:27") == 25 and minutes("19:05", "19:41") == 36 and minutes("19:08", "19:50") == 42

still(
    "The clock runs from paying to the door. Ines's cancelled order is kept as over 42; Tom's has none.",
    column(
        records(
            ["order", "paid", "stops", "label"],
            [["Nora", "19:02", "19:27", "25 min"], ["Omar", "19:05", "19:41", "36 min"], ["Ines", "19:08", "19:50", "over 42"], ["Tom", "19:10", "—", "none"]],
            focus="label",
            now=2,
        ),
        title="Friday, Bristol",
    ),
    column(
        records(
            ["order", "why"],
            [["Nora", "tapped at her door"], ["Omar", "the GPS time, tap was early"], ["Ines", "cancelled at 19:50"], ["Tom", "the kitchen said no"]],
        ),
        title="What stopped the clock",
    ),
)
