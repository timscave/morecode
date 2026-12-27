"""A fixed batch against continuous batching, on the same six made-up requests and a GPU with room
for the caches of 3 answers at once. In each step every answer in the batch writes one token, and a
step takes the same time however many are in it (assumed: in `infer-speeds` a step with 3 answers
reads for 3.14 ms against 2.74 ms with 1, as each answer also reads its own cache).
A fixed batch starts with what is waiting and runs until its last answer is done; continuous
batching lets a waiting request take a place as soon as one is free. An answer is sent as soon as
it is done in both."""

from visuals import grid, matrix, step

REQUESTS = [("A", 1, 6), ("B", 1, 2), ("C", 1, 3), ("D", 2, 3), ("E", 3, 4), ("F", 4, 2)]  # name, first step it could write, tokens
SLOTS, STEPS = 3, 10
WRITE, WAIT, NONE = 1, 0.3, 0


def fixed():
    grid_ = [[NONE] * STEPS for _ in REQUESTS]
    waiting, t = list(range(len(REQUESTS))), 1
    while waiting:
        batch = [i for i in waiting if REQUESTS[i][1] <= t][:SLOTS]
        if not batch:
            t += 1
            continue
        for i in waiting:
            if i not in batch:
                for s in range(max(REQUESTS[i][1], t), t + max(REQUESTS[b][2] for b in batch)):
                    grid_[i][s - 1] = WAIT
        for i in batch:
            for k in range(REQUESTS[i][2]):
                grid_[i][t + k - 1] = WRITE
        t += max(REQUESTS[b][2] for b in batch)
        waiting = [i for i in waiting if i not in batch]
    return grid_


def continuous():
    grid_ = [[NONE] * STEPS for _ in REQUESTS]
    left = {i: n for i, (_, _, n) in enumerate(REQUESTS)}
    batch = []
    for t in range(1, STEPS + 1):
        batch = [i for i in batch if left[i] > 0]
        for i, (_, first, _) in enumerate(REQUESTS):
            if left[i] > 0 and i not in batch and first <= t and len(batch) < SLOTS:
                batch.append(i)
        for i, (_, first, _) in enumerate(REQUESTS):
            if i in batch:
                grid_[i][t - 1] = WRITE
                left[i] -= 1
            elif left[i] > 0 and first <= t:
                grid_[i][t - 1] = WAIT
    return grid_


def done(rows):
    return [max(s + 1 for s, v in enumerate(row) if v == WRITE) for row in rows]


def times(rows):
    """Steps from the first it could write to its last token, waiting included."""
    return [end - first + 1 for end, (_, first, _) in zip(done(rows), REQUESTS)]


FIXED, CONTINUOUS = fixed(), continuous()
assert all(sum(v == WRITE for v in row) == n for row, (_, _, n) in zip(FIXED, REQUESTS))
assert all(sum(v == WRITE for v in row) == n for row, (_, _, n) in zip(CONTINUOUS, REQUESTS))
assert all(sum(row[s] == WRITE for row in g) <= SLOTS for g in (FIXED, CONTINUOUS) for s in range(STEPS))
assert done(FIXED) == [6, 2, 3, 9, 10, 8] and done(CONTINUOUS) == [6, 2, 3, 5, 7, 7]
assert times(FIXED) == [6, 2, 3, 8, 8, 5] and times(CONTINUOUS) == [6, 2, 3, 4, 5, 4]
assert sum(times(FIXED)) == 32 and sum(times(CONTINUOUS)) == 24  # means 5.3 and 4 steps
assert [sum(v == WAIT for v in row) for row in FIXED][3:] == [5, 4, 3]
assert [sum(v == WAIT for v in row) for row in CONTINUOUS][3:] == [1, 1, 2]
TOKENS = sum(n for _, _, n in REQUESTS)
assert TOKENS == 20 and 10 * SLOTS - TOKENS == 10 and 7 * SLOTS - TOKENS == 1  # places left empty


def written(rows, i, s):
    return sum(v == WRITE for v in rows[i][: s + 1])


def picture(rows, shown, now=None, bad=None):
    """Who writes in each step so far: a token's number, w for waiting, nothing when not there."""
    g = grid(rows, "tokens written", rows=[name for name, _, _ in REQUESTS], cols=[str(s + 1) for s in range(STEPS)],
             scale=(0, 1), numbers=False, hide=lambda i, j: j >= shown, now=now, bad=bad)
    for i, line in enumerate(g["cells"]):
        for j, cell in enumerate(line):
            if cell is not None and rows[i][j] != NONE:
                cell["text"] = str(written(rows, i, j)) if rows[i][j] == WRITE else "w"
    return matrix(g)


EMPTY = [(i, s) for i in (1, 2) for s in range(STEPS) if FIXED[i][s] == NONE and s < 6]
assert len(EMPTY) == 4 + 3  # B's place in steps 3 to 6, C's in 4 to 6

step("**Fixed batch**: A, B and C start together. D, E and F wait (w) until A's 6 tokens are done.", picture(FIXED, 10))
step("B is done at step 2 and C at 3, but their places stay empty until A is done: 7 places unused.", picture(FIXED, 10, bad=EMPTY))
step("**Continuous batching**, the same requests: D arrives at step 2 and waits, as 3 answers are running.", picture(CONTINUOUS, 2))
step("B is done after step 2, so at step 3 D takes its place. C is done at step 3.", picture(CONTINUOUS, 3, now=(3, 2)))
step("E and F take places as they free up, and everything is done at step 7, not 10.", picture(CONTINUOUS, 7))
WAITS = [(i, s) for i in range(len(REQUESTS)) for s in range(STEPS) if CONTINUOUS[i][s] == WAIT]
assert len(WAITS) == 1 + 1 + 2
step("Marked, the waits: D, E and F wait 1, 1 and 2 steps, against 5, 4 and 3. From arrival to last token, 4 steps on average, against 5.3.", picture(CONTINUOUS, 7, now=WAITS))
