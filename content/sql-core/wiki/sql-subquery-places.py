"""A still drawing: what a query in brackets may give, and where."""

from visuals import array, column, records, still

still(
    "What a query gives decides where it can stand.",
    column(array(["8.03"], done=[0]), title="One value", note="`total > (…)`: one column, one row."),
    column(array(["1", "2", "3"], done=[0, 1, 2]), title="A list", note="`id IN (…)`: one column, any number of rows."),
    column(
        records(["customer", "spent"], [[1, "28.20"], [2, "14.00"]], done=[0, 1]),
        title="A table",
        note="`FROM (…) spending`: with a name of its own.",
    ),
)
