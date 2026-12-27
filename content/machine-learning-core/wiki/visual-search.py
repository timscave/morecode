"""Priya's photo of a chair at Settlewood: the chair is found and cropped, made a vector, searched among the images in
stock of 50 million, ranked again with full vectors, and the closest products come back within 200 ms."""

from visuals import at, go, scene, step

NEAREST, PRODUCTS = 200, 20  # images in stock returned by the index, and products left once ranked again and grouped
BEST, NOTHING_UNDER = 0.91, 0.69  # the Arlo chair's cosine (made up), and the threshold of visual-nothing.py
assert BEST >= NOTHING_UNDER

s = scene(wide=(690, 300), narrow=(340, 460))
s.part("priya", "phone", at(60, 70, badge=(0, -48)), at(70, 60, badge=(0, -44)), name="Priya")
s.part("app", "server", at(250, 70, badge=(0, -48)), at(250, 60, badge=(0, -44)), name="Settlewood")
s.part("find", "server", at(150, 220, badge=(-78, 0)), at(70, 210, badge=(0, 66)), name="Find, crop")
s.part("embed", "server", at(350, 220, badge=(88, 0)), at(250, 210, badge=(0, 66)), name="Embedding")
s.part("index", "database", at(470, 70, badge=(0, -48), value=(0, 66)), at(250, 370, badge=(0, -48), value=(0, 70)), name="Index")
s.part("stock", "table", at(630, 70, badge=(0, -48)), at(70, 370, badge=(0, -48)), name="Stock, price")
s.wire("send", "priya", "app")
s.wire("crop", "app", "find", leave="bottom", enter="top", shift=(-14, 0), narrow={"points": [(236, 118), (236, 140), (70, 140), (70, 172)]})
s.wire("vec", "app", "embed", leave="bottom", enter="top", shift=(14, 0), narrow={"points": [(264, 118), (264, 172)]})
s.wire("search", "app", "index", narrow={"points": [(292, 60), (322, 60), (322, 370), (286, 370)]})
s.wire("filter", "stock", "index")

step(
    "Priya photographs a chair in a friend's kitchen and sends it. Settlewood has 200 ms to answer.",
    s.draw(now=["send", "app"], badges={"app": "200 ms"}, values={"index": "50M images"}, moves=[go("send", tag="photo")]),
)
step(
    "A detector finds the chair and crops it, so that most of the kitchen is left out.",
    s.draw(now=["crop", "find"], badges={"find": "1 chair"}, values={"index": "50M images"}, moves=[go("crop", tag="photo")]),
)
step(
    "The embedding model turns the crop into a vector of 256 numbers.",
    s.draw(now=["vec", "embed"], badges={"find": "1 chair", "embed": "256 numbers"}, values={"index": "50M images"}, moves=[go("vec", tag="crop")]),
)
step(
    f"The index searches only the images in stock and at the price, and returns the {NEAREST} nearest.",
    s.draw(now=["search", "filter", "index", "stock"], badges={"index": f"{NEAREST} nearest", "stock": "in stock"}, values={"index": "50M images"}, moves=[go("search", tag="vector"), go("filter", tag="in stock")]),
)
step(
    f"Settlewood ranks the {NEAREST} again with full vectors and groups them by product: {PRODUCTS} are left.",
    s.draw(now=["search", "app"], back=["search"], badges={"app": f"{PRODUCTS} products"}, values={"index": "50M images"}, moves=[go("-search", tag=f"{NEAREST} images")]),
)
step(
    f"The Arlo oak chair comes first, at a cosine of {BEST}: above {NOTHING_UNDER}, so not “nothing close”.",
    s.draw(now=["send", "priya"], back=["send"], badges={"priya": ("Arlo chair", "done"), "app": f"{PRODUCTS} products"}, values={"index": "50M images"}, moves=[go("-send", tag="20 results")]),
)
