"""A workflow and an agent: who picks the next step. The workflow is Monday's digest of new
bulletins, whose steps are known beforehand; the agent is the E-417 question, whose second step
could only be written after the first result."""

from visuals import column, records, still

still(
    "In a workflow the code fixes each next step. In an agent the model picks it, from the last result.",
    column(
        records(
            ["step", "next"],
            [["list new", "summarise"], ["summarise", "post digest"], ["post digest", "stop"]],
            focus="next",
        ),
        title="Workflow: Monday's digest",
        note="the same order every time",
    ),
    column(
        records(
            ["last result", "next step"],
            [["job: Aurora 9", "search E-417"], ["bulletin 31", "check TW-30418"], ["in stock", "order it"]],
            focus="next step",
        ),
        title="Agent: E-417 on a job",
        note="the model picks each one",
    ),
)
