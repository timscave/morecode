"""Invoice H-2291 from Halden Print to Marlow Bakery, a client of Tallyford: read, checked without a model, one field
to a person, then booked. The invoice and the readings are made up."""

from visuals import at, go, scene, step

LINES = [(250, 0.90), (2, 60.00), (1, 67.50)]  # quantity and unit price: flyers, posters, delivery
NET = round(sum(q * u for q, u in LINES), 2)
TAX = round(0.20 * NET, 2)
assert (NET, TAX, NET + TAX) == (412.50, 82.50, 495.00)

s = scene(wide=(690, 280), narrow=(340, 440))
s.part("inbox", "file", at(60, 80, badge=(0, -46)), at(70, 60, badge=(0, -46)), name="H-2291.pdf")
s.part("reader", "server", at(240, 80, badge=(0, -46)), at(250, 60, badge=(0, -46)), name="Large model")
s.part("checks", "shield", at(430, 80, badge=(0, -46)), at(250, 200, badge=(0, -46)), name="Checks")
s.part("person", "person", at(430, 220, badge=(70, 0)), at(250, 350, badge=(-90, 0)), name="Linnea")
s.part("ledger", "database", at(620, 80, badge=(0, -46), value=(0, 66)), at(70, 200, badge=(0, -46), value=(0, 66)), name="Marlow's books")
s.wire("send", "inbox", "reader")
s.wire("read", "reader", "checks", narrow={"points": [(284, 60), (322, 60), (322, 200), (282, 200)]})
s.wire("ask", "checks", "person", narrow={})
s.wire("book", "checks", "ledger", narrow={})

FIELDS = "11 of 12 + lines"
step(
    "Marlow Bakery forwards H-2291 from Halden Print: a PDF of 2 pages, with a text layer.",
    s.draw(now=["send", "reader"], badges={"inbox": "2 pages"}, moves=[go("send", tag="PDF")]),
)
step(
    "The large model fills 11 of the 12 fields and 3 lines, each scored: no due date is on it.",
    s.draw(now=["reader"], badges={"inbox": "2 pages", "reader": FIELDS}),
)
step(
    "No model: lines make €412.50, + €82.50 tax = €495.00, account on file. But the date: 31.11.",
    s.draw(now=["read", "checks"], bad=["checks"], badges={"checks": "31.11 not real"}, moves=[go("read", tag="fields")]),
)
step(
    "Only the date goes to a person: Linnea sees the page and types 30.11.2026, in 10 seconds.",
    s.draw(now=["ask", "person"], badges={"checks": "1 field", "person": ("30.11.2026", "done")}, moves=[go("ask", "-ask", tag="date?")]),
)
step(
    "Booked: 10 fields filled, the date as typed, the due date empty: Halden's terms on file apply.",
    s.draw(now=["book", "ledger"], done=["checks"], values={"ledger": "€495.00"}, badges={"ledger": ("booked", "done")}, moves=[go("book", tag="H-2291")]),
)
