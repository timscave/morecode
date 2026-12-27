"""The whole design of Tallyford's extraction: files split into invoices, the large model reading them in a batch,
checks without a model and a calibrated score, a queue for people, the books, and people's corrections and a random
audit that calibrate the score again each month."""

from visuals import at, column, scene, still

s = scene(wide=(690, 300), narrow=(340, 480))
s.part("files", "file", at(50, 60), at(70, 40), name="Files, split")
s.part("reader", "server", at(240, 60), at(260, 40), name="Large model")
s.part("checks", "shield", at(430, 60), at(260, 160), name="Checks, score")
s.part("books", "database", at(620, 60), at(260, 280), name="Clients' books")
s.part("calib", "file", at(240, 210), at(260, 400), name="Calibration")
s.part("queue", "queue", at(430, 210), at(70, 280), name="People's queue")
s.part("people", "person", at(620, 210), at(70, 400), name="People")
s.wire("send", "files", "reader")
s.wire("read", "reader", "checks", narrow={})
s.wire("book", "checks", "books", narrow={})
s.wire("low", "checks", "queue", points=[(444, 118), (444, 186)], narrow={"points": [(228, 170), (180, 170), (180, 280), (114, 280)]})
s.wire("take", "queue", "people", narrow={})
s.wire("fix", "people", "books", points=[(620, 172), (620, 118)], narrow={"points": [(95, 385), (200, 385), (200, 280), (226, 280)]})
s.wire("learn", "people", "calib", points=[(620, 268), (620, 285), (240, 285), (240, 268)], narrow={"points": [(95, 400), (232, 400)]})
s.wire("score", "calib", "checks", points=[(240, 174), (240, 140), (416, 140), (416, 118)], narrow={"points": [(288, 400), (318, 400), (318, 170), (292, 170)]})
still(
    "Batch read, checked, scored; fields under 0.995 to people, whose fixes calibrate the score.",
    column(s.draw(now=["read", "low", "take"])),
)
