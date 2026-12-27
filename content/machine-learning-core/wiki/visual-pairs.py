"""Where Settlewood's pairs of photos come from, how many there are, and what each kind teaches or gets wrong. The
counts are assumptions."""

from visuals import column, records, still

PRODUCTS, PHOTOS = 5_000_000, 50_000_000
REVIEWS = 1_200_000  # review photos with the product bought (assumed)
SEARCHES, CLICKED = 300_000, 0.2  # photo searches a day, and the share with a click (assumed)
assert PHOTOS // PRODUCTS == 10 and round(SEARCHES * CLICKED) == 60_000

still(
    "Studio pairs are many but clean, review photos few but real, and clicks follow what was shown.",
    column(
        records(
            ["pairs", "how many"],
            [["studio pair", "5M products"], ["review photo", "1.2M"], ["search, click", "60,000 a day"]],
        ),
        title="Where pairs come from",
    ),
    column(
        records(
            ["pairs", "but"],
            [["studio pair", "no room, no mess"], ["review photo", "real rooms"], ["search, click", "what it showed"]],
            now=1,
        ),
        title="What each teaches",
    ),
)
