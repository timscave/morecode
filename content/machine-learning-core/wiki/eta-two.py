"""Two estimates of one delivery: the promise before the order and the update on the way, with what each knows and
what a wrong one costs."""

from visuals import column, records, still

still(
    "Before the order, a promise from what is known then; on the way, an update from what has happened.",
    column(
        records(
            ["promise", "before the order"],
            [["knows", "the kitchen's queue"], ["", "km, hour, weather"], ["wrong costs", "orders, refunds"]],
        ),
        title="On the list and at checkout",
    ),
    column(
        records(
            ["update", "on the way"],
            [["knows", "ready, picked up"], ["", "where the courier is"], ["wrong costs", "a wait at the door"]],
        ),
        title="While Nora waits",
    ),
)
