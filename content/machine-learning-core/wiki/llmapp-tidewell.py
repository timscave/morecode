"""Tidewell's size: the numbers the lessons of LLM applications go on using."""

from visuals import at, column, scene, still

STAFF, ENGINEERS = 2_000, 1_400
QUESTIONS = 6_000
VISITS, DAYS, YEARS = 4_000, 300, 8
NOTES = VISITS * DAYS * YEARS  # one note a visit
DOCUMENT_CHUNKS = 400_000  # 20,000 documents
CHUNKS = NOTES + DOCUMENT_CHUNKS
assert NOTES == 9_600_000 and CHUNKS == 10_000_000
assert round(CHUNKS * 768 * 4 / 1e9, 1) == 30.7  # GB, 768 numbers of 4 bytes a vector
assert STAFF - ENGINEERS == 600 and QUESTIONS / STAFF == 3

s = scene(wide=(680, 112), narrow=(340, 330))
FIGURES = [("staff", "person", "2,000", "staff", 28), ("questions", "phone", "6,000", "questions a day", 268), ("chunks", "database", "10 million", "chunks to search", 460)]
for i, (id, icon, figure, what, x) in enumerate(FIGURES):
    s.part(id, icon, at(x, 74, 0.9, beside=True), at(60, 42 + i * 120, 0.9, beside=True), name=figure, note=what, big=True)
still(
    "Assumed: 2,000 staff, 1,400 of them engineers in homes, ask 6,000 questions a day of 10 million chunks: 9.6 million job notes and 400,000 of documents.",
    column(s.draw()),
)
