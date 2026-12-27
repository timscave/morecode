"""The gates of an LSTM, for one number of memory: the forget gate scales the old memory, the write
gate scales the new content, the read gate scales what is shown. The sums behind the gates are made up;
in a network each is worked out from the reading and the last output."""

import math

from visuals import column, records, still


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


A_F, A_I, A_G, A_O = 2.2, -1.4, 0.55, 1.4  # the sums for forget, write, the new content and read
C_OLD = 2.0  # the memory before this step

f, i, o = sigmoid(A_F), sigmoid(A_I), sigmoid(A_O)
g = math.tanh(A_G)
assert [round(v, 2) for v in (f, i, g, o)] == [0.90, 0.20, 0.50, 0.80]
kept, written = f * C_OLD, i * g
c = kept + written
h = o * math.tanh(c)
assert [round(v, 2) for v in (kept, written, c, h)] == [1.80, 0.10, 1.90, 0.77]

# The memory's gradient: c_t = f_t × c_(t−1) + i_t × g_t, so a step back through the memory multiplies by f.
left = {fv: fv**29 for fv in (0.99, 0.9)}
assert round(left[0.99], 2) == 0.75 and round(left[0.9], 3) == 0.047

still(
    "Gates are numbers from 0 to 1 that scale: the forget gate keeps 0.90 of the memory 2.0, the write gate lets in 0.20 of the new 0.50.",
    column(
        records(["gate", "scales", "here"], [["forget", "old memory", "0.90"], ["write", "new content", "0.20"], ["read", "memory shown", "0.80"]], focus="here"),
        title="three gates",
    ),
    column(
        records(["step", "number"], [["0.90 × 2.0", "1.80"], ["0.20 × 0.50", "0.10"], ["new memory", "1.90"], ["0.80 × tanh(1.9)", "0.77"]], focus="number", now=2),
        title="one step, memory 2.0 before",
    ),
    column(
        records(["forget", "left after 29"], [["0.99", "0.75"], ["0.90", "0.047"]], focus="left after 29"),
        title="gradient through memory",
    ),
)
