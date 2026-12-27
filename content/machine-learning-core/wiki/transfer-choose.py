"""How much of a pretrained network to train: by how many labelled photos there are, and how like the
network's own photos they are. A rule of thumb, as a table."""

from visuals import column, records, still

LIKE = [["300", "head (last blocks maybe)"], ["60,000", "head, then body"]]
UNLIKE = [["300", "earlier layer's features"], ["60,000", "all layers"]]
still(
    "A rule of thumb to start from, then check on validation photos: the fewer photos, or the less alike, the less to train.",
    column(records(["photos", "train"], LIKE, focus="train", now=0), title="photos like the old ones"),
    column(records(["photos", "train"], UNLIKE, focus="train"), title="photos unlike them"),
)
