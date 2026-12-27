"""Which tasks want the likeliest token every time, and which want one drawn at random. Leafline's
own tasks; the temperatures are typical starting points to try, not rules."""

from visuals import column, records, still

ROWS = [
    ["the pest's name", "likeliest"],
    ["JSON for the app", "likeliest"],
    ["a test run twice", "likeliest"],
    ["an answer", "drawn, T 0.7"],
    ["5 names for a bed", "drawn, T 1"],
]
assert len(ROWS) == 5

still(
    "One right answer (a name, JSON, a test): take the likeliest token. Many good ones (an answer, names): draw one.",
    column(records(["task", "pick"], ROWS, focus="pick", now=[0, 1, 2]), title="Leafline's tasks"),
)
