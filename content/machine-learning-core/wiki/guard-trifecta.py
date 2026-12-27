"""Private data, untrusted text and a way out. Each of Tidewell's tasks has two of them, and the
third is cut. The tasks and what is cut are the lesson's design, not measurements."""

from visuals import column, records, still

TASKS = {  # task: (private data, untrusted text, a way out) and what is cut
    "summary": ("yes", "yes", "cut", "no images or links out"),
    "leave": ("yes", "cut", "yes", "only the person's words"),
    "manuals": ("cut", "yes", "yes", "no job notes, no guide"),
}
for kept in TASKS.values():
    assert kept[:3].count("cut") == 1 and kept[:3].count("yes") == 2  # exactly one is removed

still(
    "Each task keeps two of the three. With one cut, a planted text can't both read private data and send it out.",
    column(
        records(["task", "data", "text", "exit"], [[task, *kept[:3]] for task, kept in TASKS.items()]),
        title="The three, for each task",
        note="data: private; text: untrusted; exit: a way out",
    ),
    column(
        records(["task", "what is cut"], [[task, kept[3]] for task, kept in TASKS.items()], focus="what is cut"),
        title="What Tidewell cuts",
    ),
)
