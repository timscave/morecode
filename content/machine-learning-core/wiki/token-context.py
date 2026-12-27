"""One vector for a word in the embedding table, and another for the same word in each sentence,
once attention has mixed in its neighbours. All the numbers are made up, to show the idea."""

from visuals import column, line, plot, point, still

# Made up. The table gives `leaves` one vector whatever the sentence.
TABLE = (0, 0)
NEAR = {"stem": (-4.5, 4), "petal": (-2.5, 5), "goes": (1.5, 5), "away": (3, 4)}
# In each sentence, the vector of `leaves` after the layers of the model: closer to what it means there.
IN_PLANT, IN_GOING = (-2.5, 2), (2.5, 2)


def gap(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


assert gap(IN_PLANT, NEAR["stem"]) < gap(TABLE, NEAR["stem"]) and gap(IN_GOING, NEAR["goes"]) < gap(TABLE, NEAR["goes"])

still(
    "“My tomato leaves are yellow” and “Who waters my basil when my neighbour leaves?”: one row of the table for leaves, two vectors in the sentences.",
    column(
        plot(
            ("1st number", -5, 5),
            ("2nd number", -1, 6),
            points=[point(x, y, label=w) for w, (x, y) in NEAR.items()]
            + [point(*TABLE, "the table", label="leaves", mark="now")]
            + [point(*IN_PLANT, "in a sentence", label="leaves ①"), point(*IN_GOING, "in a sentence", label="leaves ②")],
            lines=[line([TABLE, IN_PLANT], arrow=True), line([TABLE, IN_GOING], arrow=True)],
            groups=("the table", "in a sentence"),
            equal=True,
        ),
        title="leaves, made-up vectors",
        note="① is the tomato's leaves, ② the neighbour who leaves.",
    ),
)
