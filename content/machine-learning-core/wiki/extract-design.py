"""The whole design of Tallyford's extraction: files split into invoices, a reader, checks without a model, a
calibrated score, a queue for people, the books, and people's corrections that train the next small model."""

from visuals import at, column, scene, still

s = scene(wide=(690, 300), narrow=(340, 480))
s.part("files", "file", at(50, 60), at(70, 40), name="Files")
s.part("split", "server", at(240, 60), at(260, 40), name="Split, read")
s.part("checks", "shield", at(430, 60), at(260, 160), name="Checks, score")
s.part("books", "database", at(620, 60), at(260, 280), name="Clients' books")
s.part("large", "server", at(240, 210), at(70, 160), name="Large model")
s.part("train", "file", at(80, 210), at(260, 400), name="Monthly training")
s.part("queue", "queue", at(430, 210), at(70, 280), name="People's queue")
s.part("people", "person", at(620, 210), at(70, 400), name="People")
s.wire("send", "files", "split")
s.wire("read", "split", "checks", narrow={})
s.wire("book", "checks", "books", narrow={})
s.wire("up", "split", "large", narrow={"points": [(226, 50), (160, 50), (160, 160), (104, 160)]})
s.wire("low", "checks", "queue", narrow={"points": [(228, 170), (180, 170), (180, 280), (114, 280)]})
s.wire("take", "queue", "people", narrow={})
s.wire("fix", "people", "books", points=[(620, 172), (620, 118)], narrow={"points": [(95, 385), (200, 385), (200, 280), (226, 280)]})
s.wire("learn", "people", "train", points=[(620, 268), (620, 285), (80, 285), (80, 268)], narrow={"points": [(95, 400), (232, 400)]})
still(
    "Read, checked, scored; fields under 0.995 go to people, whose fixes train the next small model.",
    column(s.draw(now=["read", "low", "take"])),
)
