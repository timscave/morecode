"""One prompt, made clearer a part at a time. Every reply is made up for the lesson: nothing here is
the output of a model. What a paper or a guide measured is in the lesson, and Tidewell's 120 test
questions decide for Tidewell."""

from visuals import records, step

COLS = ["part", "says"]
SLOTS = ["task", "rule", "role", "example", "format"]
NONE = "–"


def prompt(parts, reply, now=None):
    """The five parts, those not added yet marked `–`, then three lines of the made-up reply."""
    have = dict(parts)
    rows = [[slot, have.get(slot, NONE)] for slot in SLOTS]
    rows += [["reply" if i == 0 else "", line] for i, line in enumerate(reply + [""] * (3 - len(reply)))]
    for slot, text in rows:
        assert len(slot) <= 7 and len(text) <= 25, (slot, text)  # a table of at most 36 characters across
    return records(COLS, rows, focus="says", now=[SLOTS.index(n) for n in now], open=[5, 6, 7])


TASK_VAGUE = ("task", "Tell me about E-417.")
TASK = ("task", "Aurora 7, E-417: cause?")
RULE = ("rule", "only the chunks; cite one")
ROLE = ("role", "Tidewell's service desk")
EXAMPLE = ("example", "E-501: pump. Source: 3")
FORMAT = ("format", "cause/check/source lines")

step(
    "A vague prompt. Every reply in these steps is made up for the lesson, not the output of a real run.",
    prompt([TASK_VAGUE], ["A fault code. It can", "mean several things.", "See the manual."], now=["task"]),
)
step(
    "Say what is wanted and from which texts: which pump, which question, and to cite a chunk.",
    prompt([TASK, RULE], ["Fan motor too hot.", "Source: bulletin 44."], now=["task", "rule"]),
)
step(
    "A role is added. In this made-up reply it changes the voice, and the facts stay the same.",
    prompt([TASK, RULE, ROLE], ["Good question! The fan", "motor is too hot.", "Source: bulletin 44."], now=["role"]),
)
step(
    "An example is added. The reply takes the example's shape: Cause, then Source.",
    prompt([TASK, RULE, ROLE, EXAMPLE], ["Cause: fan motor too hot.", "Source: bulletin 44."], now=["example"]),
)
step(
    "A format is added. It names the fields the app reads. Each version is then run on the 120 questions.",
    prompt(
        [TASK, RULE, ROLE, EXAMPLE, FORMAT],
        ["Cause: fan motor too hot.", "Check: fan blades free.", "Source: bulletin 44."],
        now=["format"],
    ),
)
