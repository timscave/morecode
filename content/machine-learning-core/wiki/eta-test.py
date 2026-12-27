"""What an A/B test of a new estimate has to look at: a time changes what customers order and when couriers are sent,
so the test counts both, and it is split by city and half-hour, as couriers are shared."""

from visuals import column, records, still

still(
    "A shorter time sells more, is late more often and sends couriers later. Split by city and half-hour.",
    column(
        records(
            ["it changes", "so measure"],
            [["what people order", "orders a visit"], ["how often late", "late, refunds"], ["when couriers go", "minutes waiting"], ["shared couriers", "split by time"]],
            focus="so measure",
        ),
        title="A test of a new estimate",
    ),
)
