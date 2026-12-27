"""Writing “Cover it now.” after “frost hit basil”, with and without a cache of keys and values.
Each round writes one token. Without a cache, a round works out the keys and values of every token
again; with one, only the token added last, and it reads the rest from the cache."""

from visuals import grid, matrix, step

TOKENS = ["frost", "hit", "basil", "Cover", "it", "now"]
PROMPT, ROUNDS = 3, 4  # the 4 rounds write Cover, it, now and the full stop
NEW, READ = 1, 0.4


def rounds(cache):
    """Round r reads the prompt and the r − 1 tokens written before it."""
    rows = []
    for r in range(ROUNDS):
        there = PROMPT + r
        rows.append([(READ if cache and r > 0 and j < there - 1 else NEW) if j < there else None for j in range(len(TOKENS))])
    return rows


def count(rows, kind):
    return sum(v == kind for row in rows for v in row)


AGAIN, CACHED = rounds(False), rounds(True)
assert count(AGAIN, NEW) == 3 + 4 + 5 + 6 == 18 and count(CACHED, NEW) == 3 + 1 + 1 + 1 == 6
assert count(CACHED, READ) == 3 + 4 + 5 == 12

# Leafline: 1,000 tokens of question and notes, then an answer of 200.
NOTES, ANSWER = 1_000, 200
without = sum(NOTES + r for r in range(ANSWER))  # round r works on the notes and the r tokens written
with_cache = NOTES + (ANSWER - 1)  # the notes once, then each token written except the last
assert (without, with_cache) == (219_900, 1_199)


def picture(rows, shown, now=None, done=None):
    return matrix(
        grid(rows, "keys and values", rows=[f"round {r + 1}" for r in range(ROUNDS)], cols=TOKENS, scale=(0, 1),
             numbers=lambda v: "new" if v == NEW else "read", hide=lambda i, j: i >= shown, now=now, done=done)
    )


step("No cache. Round 1 works out the keys and values of frost, hit and basil, and writes Cover.", picture(AGAIN, 1))
step("Every round works through the whole text again: 3 + 4 + 5 + 6 = 18 tokens for 4 rounds.", picture(AGAIN, 4))
step("With a cache, round 1 works through the same 3 tokens, and their keys and values are kept: marked.", picture(CACHED, 1, done=[(0, j) for j in range(PROMPT)]))
step("Each later round works out only the newest token, and reads the rest: 6 new, not 18. For Leafline's question, notes and answer: 1,199, not 219,900.", picture(CACHED, 4))
step("Still, round 4 reads all 5 earlier keys and values: the cache saves the work, not the reading.", picture(CACHED, 4, now=[(3, j) for j in range(5)]))
