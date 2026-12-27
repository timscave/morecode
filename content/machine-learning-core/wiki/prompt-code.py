"""Prompts as code: what sits in the repository, and how a change goes in."""

from visuals import column, records, still

FILES = [
    ["answer.md", "instructions"],
    ["tools.json", "3 tool definitions"],
    ["model.txt", "the model version"],
    ["tests.jsonl", "120 questions + keys"],
    ["runs/v8.json", "answers + scores"],
]
STEPS = [
    ["1", "change one thing"],
    ["2", "run the 120 questions"],
    ["3", "compare with the last run"],
    ["4", "read the changed answers"],
    ["5", "keep it, or drop it"],
]
for rows in (FILES, STEPS):
    assert all(len(a) + len(b) <= 33 for a, b in rows), rows

still(
    "A prompt is a file in the repository with a test of its own: one change, a run of the 120 questions, a comparison, then keep or drop.",
    column(records(["file", "holds"], FILES, focus="holds"), title="In the repository"),
    column(records(["step", "a change"], STEPS, focus="a change"), title="A change goes in"),
)
