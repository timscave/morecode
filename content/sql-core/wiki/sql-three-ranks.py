"""A still drawing: three numberings of the same wages."""

from visuals import column, records, still

WAGES = ["24", "18", "15", "15", "13"]
rank = [1 + sum(float(o) > float(w) for o in WAGES) for w in WAGES]
dense = [1 + len({o for o in WAGES if float(o) > float(w)}) for w in WAGES]
assert rank == [1, 2, 3, 3, 5] and dense == [1, 2, 3, 3, 4]
still(
    "Two people earn 15. Only the rows from there on differ.",
    column(
        records(
            ["wage", "row_number", "rank", "dense_rank"],
            [[w, n + 1, rank[n], dense[n]] for n, w in enumerate(WAGES)],
            open=[2, 3],
            notes={4: "rank skips 4"},
        )
    ),
)
