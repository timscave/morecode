"""Personal data in prompts, logs and a tuning set: what to leave out of each, how long it is
kept and who reads it. The 30 days and the 3 on call are assumptions of the lesson."""

from visuals import column, records, still

still(
    "Three places hold personal data. Leave out what the work doesn't need, then limit how long and who.",
    column(
        records(
            ["place", "leave out"],
            [["prompt", "phone, key code"], ["log", "note text, names"], ["tuning", "all personal data"]],
            focus="leave out",
        ),
        title="Leave out",
    ),
    column(
        records(
            ["place", "kept", "read by"],
            [["prompt", "one call", "the model"], ["log", "30 days", "3 on call"], ["tuning", "hard to undo", "trainers"]],
            focus="kept",
        ),
        title="Kept for, and read by",
        note="assumed: 30 days, 3 people",
    ),
)
