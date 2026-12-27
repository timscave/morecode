"""What the model really gets: one text made of parts, counted in tokens, inside a window. Tidewell's
fourth question of a chat. The sizes of the parts are assumed (docs/architecture/content.md)."""

from visuals import bars, column, still

WINDOW = 8_000  # assumed: small on purpose, so that a picture can show it fill up
PARTS = {
    "Instructions": 500,
    "Tools (3)": 1_000,
    "Chunks (5)": 5 * 400,  # the search's 5 chunks of 400 tokens, as in the lesson on RAG
    "History (3)": 3 * 300,  # three earlier turns: a question of 40 tokens and an answer of 260
    "Question": 40,
}
read = sum(PARTS.values())
left = WINDOW - read
assert PARTS["Chunks (5)"] == 2_000 and PARTS["History (3)"] == 900
assert read == 4_440 and left == 3_560
assert 40 + 260 == 300

still(
    f"Tidewell's fourth question of a chat, in tokens: one text of {read:,} in this order. Of an assumed window of {WINDOW:,}, {left:,} are left for the answer.",
    column(
        bars(
            ("Instructions", PARTS["Instructions"], "500", "file"),
            ("Tools (3)", PARTS["Tools (3)"], "1,000", "key"),
            ("Chunks (5)", PARTS["Chunks (5)"], "2,000", "file"),
            ("History (3)", PARTS["History (3)"], "900", "person"),
            ("Question", PARTS["Question"], "40", "person", "now"),
            ("Left to write", left, f"{left:,}", None, "done"),
        ),
        title="One request, in tokens",
    ),
)
