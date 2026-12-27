"""A fact at the start, in the middle and at the end of a long prompt. The curves are ASSUMED, drawn
after what one paper measured on models of 2023 (a dip in the middle for most of them, none for
some). They are not a measure of any model: Tidewell would move the chunk with the answer and score
its own questions."""

from visuals import column, line, plot, still

PLACES = range(1, 11)  # 10 chunks of 400 tokens: 4,000 tokens
DIPS = [92, 86, 79, 73, 68, 68, 72, 79, 86, 92]  # assumed: share answered right, in 100
FLAT = [76] * 10  # assumed
assert len(DIPS) == len(FLAT) == len(PLACES)
assert min(DIPS) == DIPS[4] == DIPS[5] and DIPS[0] > DIPS[4] < DIPS[-1]

still(
    "Assumed, not measured: answers right when the chunk with the answer is at each of 10 places in the prompt, for a model with a dip in the middle and one without.",
    column(
        plot(
            ("place of the answer", 1, 10),
            ("answered right (%)", 0, 100),
            lines=[line(list(zip(PLACES, DIPS)), name="dips"), line(list(zip(PLACES, FLAT)), name="flat")],
        ),
        title="10 chunks, 4,000 tokens",
    ),
)
