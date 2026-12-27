"""Recall@10 of Settlewood's photo search on made-up vectors: measured with studio photos it looks perfect; with
shoppers' kitchen photos it is far lower, a crop of the object helps, and training on changed photos helps more."""

import math
import random

from visuals import bars, column, still

# Made-up vectors of 12 numbers, a small stand-in for the real 256 (an assumption, not a trained model). Each of 1,000
# products has a direction; a photo's vector is that direction plus what else is in the photo, then scaled to length 1.
# A studio photo adds the same white background to every product and a little noise; a shopper's photo adds a room of
# its own, of weight 1.1 uncropped, and noise. A crop keeps 0.4 of the room's weight (assumed); a model trained on
# changed photos (pasted rooms, other light) gives the room half the weight again, 0.2 of it (assumed).
D, PRODUCTS, PHOTOS, K = 12, 1_000, 200, 10
STUDIO_NOISE, SHOPPER_NOISE, ROOM, WHITE = 0.08, 0.22, 1.1, 0.3
CASES = [("studio photos", 1.0), ("kitchen photos", ROOM), ("cropped", 0.4 * ROOM), ("cropped, changed photos", 0.2 * ROOM)]
SEED = 35


def unit(v):
    n = math.sqrt(sum(a * a for a in v))
    return [a / n for a in v]


def recalls(seed):
    rng = random.Random(seed)

    def noise(s):
        return [rng.gauss(0, s) for _ in range(D)]

    products = [unit(noise(1)) for _ in range(PRODUCTS)]
    white = unit(noise(1))

    def studio(p):
        return unit([a + WHITE * w + n for a, w, n in zip(p, white, noise(STUDIO_NOISE))])

    def shopper(p, room_weight):
        room = unit(noise(1))
        return unit([a + room_weight * r + n for a, r, n in zip(p, room, noise(SHOPPER_NOISE))])

    index = [studio(p) for p in products]  # one studio photo of each product is searched
    asked = rng.sample(range(PRODUCTS), PHOTOS)  # the photos are of products Settlewood sells
    found = []
    for name, weight in CASES:
        hits = 0
        for i in asked:
            q = studio(products[i]) if name == "studio photos" else shopper(products[i], weight)
            cosines = [sum(a * b for a, b in zip(q, v)) for v in index]  # exact search: every product
            hits += sum(1 for c in cosines if c > cosines[i]) < K  # its product is in the first 10
        found.append(round(hits / PHOTOS, 2))
    return found


SHOWN = recalls(SEED)
assert SHOWN == [1.0, 0.38, 0.78, 0.86], SHOWN
# Over seeds 0 to 99 (a run of about 90 seconds, kept here) the medians are 1.00, 0.39, 0.78 and 0.85: seed 35 is typical.
# Kitchen photos range 0.27 to 0.47 over those seeds, 0.33 to 0.43 in 90 of 100: "0.3 to 0.5" on the page.
MEDIANS = [1.0, 0.39, 0.775, 0.85]
assert all(abs(a - b) <= 0.02 for a, b in zip(SHOWN, MEDIANS))

still(
    "Made-up vectors, 200 photos: studio photos, the wrong test, give 1.00; kitchen photos give 0.38.",
    column(
        bars(
            *[
                (name, value, f"{value:.2f}", "file" if name == "studio photos" else "phone", "now" if i == 3 else None)
                for i, ((name, _), value) in enumerate(zip(CASES, SHOWN))
            ]
        ),
        title="Recall@10, 1,000 products",
        note="Studio photos are what the shop has; shoppers send kitchen photos. Crop and changes are assumed.",
    ),
)
