"""A still drawing: staff as people, and staff as managers."""

from visuals import column, records, still

STAFF = [(1, "Greta", None), (2, "Pavel", 1), (4, "Tomas", 1), (5, "Wren", 4)]
NAMES = {i: name for i, name, _ in STAFF}
joined = [[name, NAMES[boss]] for _, name, boss in STAFF if boss]
assert joined[-1] == ["Wren", "Tomas"]
still(
    "Wren's `manager_id` is 4. In the second copy of the same table, 4 is Tomas.",
    column(records(["id", "name", "manager_id"], [[i, n, b or "NULL"] for i, n, b in STAFF], now=3), title="staff person"),
    column(records(["id", "name"], [[i, n] for i, n, _ in STAFF], now=2), title="staff boss"),
    column(records(["name", "manager"], joined, done=2), title="Joined", note="Greta has no manager, so no row."),
)
