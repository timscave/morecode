"""A still drawing: five submissions, counted three ways."""

from visuals import column, records, still

ROWS = [(1, "accepted"), (1, "wrong answer"), (2, "accepted"), (2, None), (1, "accepted")]
statuses = [status for _, status in ROWS if status]
learners = {learner for learner, _ in ROWS}
assert (len(ROWS), len(statuses), len(learners)) == (5, 4, 2)

still(
    "Five submissions by two learners. One is still being judged, so its status is NULL.",
    column(records(["learner_id", "status"], [[who, status or "NULL"] for who, status in ROWS], open=3), title="submissions"),
    column(
        records(
            ["count", "gives"],
            [["*", len(ROWS)], ["status", len(statuses)], ["DISTINCT learner_id", len(learners)]],
        ),
        title="Three counts",
        note="Rows, values that are there, and different values.",
    ),
)
