"""A category with 50,000 values: columns per bike for four ways, and what each does with a value never seen."""

from visuals import bars, step

MODELS, BIKES = 50_000, 6_000_000
assert BIKES * MODELS == 300_000_000_000  # cells of one column each; 6 million of them are a 1
assert MODELS // 1_000 == 50  # models to a bucket, on average


def picture(now=None):
    names = ["a column each", "common + other", "hashed buckets", "embedding"]
    values = [MODELS, 1_000, 1_000, 8]
    texts = ["50,000 columns", "1,000 columns", "1,000 columns", "8 numbers"]
    return bars(*[(n, v, t, None, "now" if n == now else None) for n, v, t in zip(names, values, texts)])


step(
    "Cranklet has 50,000 bike models. One column each: 50,000 columns, and a bike has a 1 in just one.",
    picture("a column each"),
)
step(
    "A model unseen in training has no column: an encoder fails or writes only zeros.",
    picture("a column each"),
)
step(
    "Keep the 999 commonest and put the rest in `other`: 1,000 columns. A new model goes in `other`.",
    picture("common + other"),
)
step(
    "Or hash each name to one of 1,000 buckets. A new model lands in one, shared with 50 others on average.",
    picture("hashed buckets"),
)
step(
    "An embedding: 8 numbers for each model, learned, and one shared row kept for rare and new models.",
    picture("embedding"),
)
