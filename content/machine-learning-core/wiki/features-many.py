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
    "Cranklet has 50,000 bike models. A column for each: 50,000 columns for every bike, and one of them is a 1.",
    picture("a column each"),
)
step(
    "A model never seen in training has no column. An encoder either fails or writes 50,000 zeros: nothing says which bike it is.",
    picture("a column each"),
)
step(
    "Keep the 999 commonest models, and put every other one in an `other` column: 1,000 columns. A new model goes there.",
    picture("common + other"),
)
step(
    "Or hash each name to one of 1,000 buckets. A new model lands in a bucket, shared on average with 50 others.",
    picture("hashed buckets"),
)
step(
    "Or learn an embedding: 8 numbers for each model, fitted with the rest. A new model gets the shared `other` row.",
    picture("embedding"),
)
