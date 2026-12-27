"""recall@k, reciprocal rank and NDCG, worked out on one printed list: the vector search's first 5
chunks for "E-417, frozen solid", graded by Tidewell's engineering leads."""

import math

from visuals import column, records, still

# The vector search's 5 chunks, in order, as in `vector-hybrid`, with the grade a lead gave each:
# 2 has the answer, 1 helps, 0 doesn't.
RESULTS = [("note 58213", 1), ("note 61007", 0), ("bulletin 31", 2), ("manual A9 §4", 0), ("manual A9 §7", 1)]
RELEVANT = {"bulletin 31": 2, "manual A9 §7": 1, "note 58213": 1}  # every graded chunk above 0, found or not


def recall_at(k):
    return sum(1 for name, _ in RESULTS[:k] if name in RELEVANT) / len(RELEVANT)


def reciprocal_rank():
    return next(1 / r for r, (name, _) in enumerate(RESULTS, 1) if name in RELEVANT)


def discount(rank):
    return 1 / math.log2(rank + 1)


def dcg(grades):
    """Each grade is the gain, divided by log2(rank + 1): lower places count less."""
    return sum(g * discount(r) for r, g in enumerate(grades, 1))


found = dcg([g for _, g in RESULTS])
best = dcg(sorted(RELEVANT.values(), reverse=True))  # the same chunks in the best order
ndcg = found / best
assert (round(recall_at(3), 2), recall_at(5), reciprocal_rank()) == (0.67, 1, 1)
assert (round(found, 2), round(best, 2), round(ndcg, 2)) == (2.39, 3.13, 0.76)
assert round(round(found, 2) / round(best, 2), 2) == 0.76  # from the printed numbers too
mrr = (1 + 1 / 2 + 1 / 4) / 3  # this question and two others of the set, first relevant at 1, 2 and 4
assert round(mrr, 2) == 0.58

still(
    "One question, its 5 results and their grades. recall@3 0.67, recall@5 1.00, reciprocal rank 1, NDCG@5 = 2.39 / 3.13 = 0.76.",
    column(records(["#", "chunk", "grade"], [[r, name, g] for r, (name, g) in enumerate(RESULTS, 1)], focus="grade", now=[0, 2, 4]), title="The 5 results"),
    column(
        records(["#", "discount", "grade × it"], [[r, f"{discount(r):.2f}", f"{g * discount(r):.2f}"] for r, (_, g) in enumerate(RESULTS, 1)] + [["", "DCG", f"{found:.2f}"]], focus="grade × it"),
        title="1 / log₂(rank + 1)",
    ),
    column(
        records(
            ["measure", "value"],
            [["recall@3", f"{recall_at(3):.2f}"], ["recall@5", f"{recall_at(5):.2f}"], ["reciprocal rank", "1"], ["ideal DCG", f"{best:.2f}"], ["NDCG@5", f"{ndcg:.2f}"]],
            focus="value",
            now=4,
        ),
        title="3 relevant chunks",
    ),
)
