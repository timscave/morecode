"""A tool as the model meets it: a description it reads, a call it writes and a result it reads.
The field names are those of the MCP specification of 2026-07-28, simplified: a real message has
more fields around them."""

from visuals import column, records, still

still(
    "Simplified, in the shape MCP gives them: the description the model reads, a call, and a result.",
    column(
        records(
            ["field", "value"],
            [["name", "check_part"], ["description", "Stock and price."], ["", "Does not order."], ["inputSchema", "part, like TW-30418"]],
            focus="value",
        ),
        records(
            ["says", "content"],
            [["bad", "Error 500"], ["better", "No such part."], ["", "Try a number like"], ["", "TW-30418."]],
            focus="content",
            now=[1, 2, 3],
        ),
        title="What the model reads",
        note="a description, and the error of a failed call",
    ),
    column(
        records(
            ["field", "value"],
            [["method", "tools/call"], ["name", "check_part"], ["arguments", "part: TW-30418"]],
            focus="value",
            now=[1, 2],
        ),
        records(
            ["field", "value"],
            [["content", "in stock, €38"], ["isError", "false"]],
            focus="value",
        ),
        title="What it writes, and what comes back",
        note="the call is written by the model",
    ),
)
