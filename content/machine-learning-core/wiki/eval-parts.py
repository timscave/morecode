"""Five scores for each question, and Tidewell's results on its 120 test questions, ASSUMED (docs/
architecture/content.md). The 18 wrong answers are the ones of the lesson on RAG: 4 with no document, 9
not found, 5 found and not used."""

from visuals import column, records, still

TOTAL, NO_DOCUMENT = 120, 6  # 6 questions that no document answers: the right reply is "not known"
WITH_DOCUMENT = TOTAL - NO_DOCUMENT
NOT_THERE, NOT_FOUND, NOT_USED = 4, 9, 5  # wrong answers by where they went wrong
wrong = NOT_THERE + NOT_FOUND + NOT_USED
right = TOTAL - wrong
found = WITH_DOCUMENT - NOT_FOUND  # the chunk with the answer is among the 5
right_with_document = found - NOT_USED
right_without = NO_DOCUMENT - NOT_THERE  # said "not known"
assert (wrong, right, found, WITH_DOCUMENT) == (18, 102, 105, 114)
assert right_with_document + right_without == right == 100 + 2
assert 3_540 + 260 == 3_800  # input and output tokens of one question, as in the lesson on prompts

ASK = [
    ["retrieval", "answer chunk in the 5?"],
    ["answer", "matches the key?"],
    ["format", "cites a chunk, parses?"],
    ["cost", "tokens in and out"],
    ["time", "seconds to the answer"],
]
RESULT = [
    ["retrieval", f"{found} of {WITH_DOCUMENT}"],
    ["answer", f"{right} of {TOTAL}"],
    ["format", "117 of 120"],  # assumed
    ["cost", "3,800 tokens"],  # assumed: 3,540 in and 260 out, a question with no history
    ["time", "p95 6.8 s"],  # assumed
]

still(
    "Each question gets five scores, so that a wrong answer can be traced to a part. The results on Tidewell's 120 questions are assumed.",
    column(records(["part", "asks"], ASK, focus="asks"), title="Scored for each question"),
    column(records(["part", "of the 120"], RESULT, focus="of the 120"), title="Tidewell's results, assumed"),
)
