"""Leafline's size: the numbers the lessons of Language models go on using. All are assumptions."""

from visuals import column, records, still

QUESTIONS = 50_000  # a day
QUESTION, NOTES, ANSWER = 40, 1_000, 200  # tokens: the question, the question with its notes, the answer
VOCABULARY, WIDTH = 32_000, 2_048
WRITTEN = 600  # answers written by Leafline's own gardeners
assert QUESTIONS * ANSWER == 10_000_000  # answer tokens a day

still(
    "Assumed: 50,000 questions a day. Each is about 40 tokens, 1,000 with the gardener's notes, and its answer about 200.",
    column(
        records(
            ["what", "how much"],
            [["questions", "50,000 a day"], ["a question", "about 40 tokens"], ["with its notes", "about 1,000 tokens"], ["an answer", "about 200 tokens"]],
            focus="how much",
        ),
        title="Its texts",
    ),
    column(
        records(
            ["what", "how much"],
            [["vocabulary", "32,000 tokens"], ["a token's vector", "2,048 numbers"], ["by its gardeners", f"{WRITTEN} answers"]],
            focus="how much",
        ),
        title="Its model",
    ),
)
