"""The whole design of Settlewood's photo search: a detector and an embedding model on each search, an index of 50
million vectors searched within what is in stock, the 200 found ranked again with full vectors, new products embedded
as they arrive, and labelled pairs that train the next model."""

from visuals import at, column, scene, still

s = scene(wide=(690, 300), narrow=(340, 480))
s.part("phone", "phone", at(50, 60), at(70, 40), name="Shoppers")
s.part("search", "server", at(240, 60), at(260, 40), name="Search, rank")
s.part("model", "server", at(430, 60), at(260, 160), name="Embedding")
s.part("train", "file", at(620, 60), at(260, 400), name="Training")
s.part("stock", "table", at(50, 210), at(70, 280), name="Stock, price")
s.part("index", "database", at(240, 210), at(70, 160), name="Index of 50M")
s.part("new", "file", at(430, 210), at(260, 280), name="New products")
s.part("pairs", "table", at(620, 210), at(70, 400), name="Labelled pairs")
s.wire("ask", "phone", "search")
s.wire("embed", "search", "model", narrow={})
s.wire("find", "search", "index", narrow={"points": [(226, 52), (180, 52), (180, 160), (104, 160)]})
s.wire("filter", "stock", "index", narrow={})
s.wire("add", "new", "index", points=[(396, 210), (274, 210)], narrow={"points": [(226, 280), (160, 280), (160, 172), (104, 172)]})
s.wire("clicks", "search", "pairs", points=[(260, 118), (260, 140), (540, 140), (540, 210), (586, 210)], narrow={"points": [(294, 40), (332, 40), (332, 345), (70, 345), (70, 362)]})
s.wire("learn", "pairs", "train", narrow={})
s.wire("ship", "train", "model", narrow={"points": [(294, 400), (314, 400), (314, 160), (294, 160)]})
still(
    "Each search: a crop, a vector, the index of what is in stock, ranked again. Pairs train the next model.",
    column(s.draw(now=["ask", "embed", "find"])),
)
