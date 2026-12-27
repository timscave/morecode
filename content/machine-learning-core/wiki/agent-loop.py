"""The loop of one Tidewell question: the model reads the whole text, asks for a tool or answers,
and the program adds the result. The sizes are assumptions: 2,000 tokens to start (instructions,
tool descriptions, the question) and 500 added by each call and its result (100 and 400)."""

from visuals import records, step

START, ADDED = 2_000, 500
ASKS = ["get_job", "search", "check_part", "order_part", "the answer"]
READS = [START + ADDED * t for t in range(len(ASKS))]
assert READS == [2_000, 2_500, 3_000, 3_500, 4_000]
TOTAL = sum(READS)
assert TOTAL == 15_000 == 5 * START + ADDED * (5 * 4 // 2)
assert TOTAL - READS[-1] == 11_000  # the text of the last turn, read again


def table(upto, now=None, total=False):
    rows = []
    for t, ask in enumerate(ASKS):
        if t < upto:
            rows.append([t + 1, ask, f"{READS[t]:,}", f"{START if t == 0 else ADDED:,}"])
        else:
            rows.append([t + 1, "–", "–", "–"])
    rows.append(["all", "", f"{TOTAL:,}" if total else "–", f"{READS[-1]:,}" if total else "–"])
    return records(["turn", "asks", "reads", "new"], rows, focus="reads", now=now)


step("**Look**: turn 1, the model reads the 2,000 tokens to start and asks for `get_job`.", table(1, now=0))
step("**Act** and **look again**: the call and its result add 500 tokens. It reads 2,500 and asks for `search`.", table(2, now=1))
step("Turn 3 reads 3,000 tokens: everything before, and the bulletin that came back. It asks for `check_part`.", table(3, now=2))
step("Turn 4 reads 3,500 and asks for `order_part`: TW-30418 costs €38, under €250.", table(4, now=3))
step("**Stop**: turn 5 reads 4,000 tokens and writes the answer, not a request.", table(5, now=4))
step("The last text is 4,000 tokens, but 15,000 were read in all: 4,000 for the first time, 11,000 again.", table(5, now=5, total=True))
