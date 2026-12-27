"""Where Leafline's time goes, and what to try first for each. A list to start from, not a rule:
measure first."""

from visuals import column, records, still

ROWS = [
    ["slow first token", "a prefix cache"],
    ["slow next tokens", "8 bits, guesses"],
    ["few answers fit", "smaller cache"],
    ["places sit empty", "continuous batch"],
]

still(
    "Long notes: reuse their cache. Each token slow: fewer bits, or guesses. Memory full: a smaller cache. Places empty: continuous batching.",
    column(records(["what is slow", "try first"], ROWS, focus="try first"), title="Where the time goes"),
)
