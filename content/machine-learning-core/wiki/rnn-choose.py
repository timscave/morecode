"""Which one when: lags in a boosted tree, a recurrent network or a transformer, for a series read every
10 minutes. The work of each on a week of readings is counted; where to start is a rule of thumb."""

from visuals import column, records, still

WEEK = 7 * 144  # readings in a week, every 10 minutes
assert WEEK == 1008 and WEEK * WEEK == 1_016_064

still(
    "Start with a baseline, then lags in a boosted tree; a recurrent network reads a stream step by step, a transformer looks back at all of it.",
    column(
        records(["model", "work"], [["lags + trees", "the lags you pick"], ["recurrent", "1,008 steps in turn"], ["transformer", "1,016,064 pairs"]], focus="work"),
        title="on a week of readings",
    ),
    column(
        records(["model", "when"], [["lags + trees", "a table, few lags"], ["recurrent", "a stream, in turn"], ["transformer", "long, much data"]], focus="when", now=0),
        title="where to start",
    ),
)
