"""A chat grows until the window is full, and three ways make room. Tidewell's tokens (assumed sizes in
docs/architecture/content.md): the start 1,500, five chunks of 400, a turn of 300 (a question of 40 and
an answer of 260), the new question 40, in a window of 8,000. An answer may be up to 1,000 tokens. The
first bar of each step is the window, so that all bars share one scale."""

from visuals import bars, step

WINDOW, START, CHUNKS, QUESTION, TURN, CAP = 8_000, 1_500, 5 * 400, 40, 300, 1_000
SUMMARY = 300  # assumed: what the model writes from the 6 oldest turns
assert 40 + 260 == TURN


def play(say, history, bad=False):
    left = WINDOW - (START + CHUNKS + history + QUESTION)
    step(
        say.format(left=f"{left:,}", h=f"{history:,}"),
        bars(
            ("Window", WINDOW, f"{WINDOW:,}", None),
            ("Start", START, f"{START:,}", "file"),
            ("Chunks (5)", CHUNKS, f"{CHUNKS:,}", "file"),
            ("History", history, f"{history:,}", "person", "now"),
            ("Question", QUESTION, "40", "person"),
            ("Left to write", left, f"{left:,}", None, "bad" if bad else "done"),
        ),
    )
    return left


left = {}
left[1] = play("Question 1: no history. Of an assumed window of 8,000 tokens, {left} are left to write in.", 0)
left[6] = play("Question 6: 5 turns before it, {h} tokens. {left} are left.", 5 * TURN)
left[12] = play("Question 12: 11 turns, {h}. {left} are left: an answer of up to 1,000 still fits.", 11 * TURN)
left[13] = play("Question 13: 12 turns, {h}. {left} are left: an answer of up to 1,000 no longer fits.", 12 * TURN, bad=True)
left["cut"] = play("Cut: keep the last 6 turns, {h}. {left} are left, and the first 6 are forgotten.", 6 * TURN)
left["sum"] = play("Summarise: 6 oldest turns become 300 tokens the model writes, plus 6 kept: {h}. {left} left.", SUMMARY + 6 * TURN)
left["look"] = play("Look up again: the last 2 turns and the 2 that match, {h}. {left} left, if the search finds them.", 4 * TURN)

assert left[1] == 4_460 and left[6] == 2_960 and left[12] == 1_160 and left[13] == 860 < CAP <= left[12]
assert (left["cut"], left["sum"], left["look"]) == (2_660, 2_360, 3_260)
