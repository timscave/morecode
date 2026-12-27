"""Recall@k of a photo search on five labelled shoppers' photos: the share whose product is among the first k
results."""

from visuals import column, records, still

# Where each photo's product came in the results (None: not in the first 50). Made up for the picture.
PHOTOS = [("Arlo chair", 1), ("floor lamp", 4), ("wool rug", 12), ("sofa", 2), ("shelf", None)]


def recall(k):
    return sum(1 for _, rank in PHOTOS if rank is not None and rank <= k) / len(PHOTOS)


assert (recall(1), recall(10), recall(50)) == (0.2, 0.6, 0.8)


def yes(rank, k):
    return "yes" if rank is not None and rank <= k else "no"


still(
    "1 photo of 5 finds its product first, 3 in the first 10: recall@1 is 0.2, recall@10 0.6.",
    column(
        records(
            ["photo", "rank", "in 1", "in 10"],
            [[name, "over 50" if rank is None else rank, yes(rank, 1), yes(rank, 10)] for name, rank in PHOTOS]
            + [["recall", "", f"{recall(1):.1f}", f"{recall(10):.1f}"]],
            focus="in 10",
            now=5,
        ),
        title="Five shoppers' photos",
    ),
)
