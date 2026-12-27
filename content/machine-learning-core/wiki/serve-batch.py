"""A call to a model on a GPU has a fixed cost that a batch shares. One at a time, requests wait for
the ones before them when they come fast; in batches of 8 they wait for each other when they come
slowly. Waiting plus computing is worked out for each of 16 requests."""

from visuals import line, plot, step

FIXED, EACH = 6, 1  # assumed: a call takes 6 ms, plus 1 ms for each request in it


def call(k):
    return FIXED + EACH * k


def latencies(gap, k, count=16):
    """Waiting plus computing, in ms, for requests that come every `gap` ms and are answered k at a
    time: a call starts when its last request is in and the machine is free, and all k leave together."""
    arrivals = [gap * i for i in range(count)]
    free, found = 0, []
    for start in range(0, count, k):
        group = arrivals[start : start + k]
        begin = max(group[-1], free)
        free = begin + call(len(group))
        found += [free - a for a in group]
    return found


single_slow = latencies(10, 1)  # a request every 10 ms: 100 a second
single_fast = latencies(3, 1)  # every 3 ms: 333 a second
batch_fast = latencies(3, 8)
batch_slow = latencies(10, 8)
assert single_slow == [7] * 16
assert single_fast[0] == 7 and single_fast[1] == 11 and single_fast[15] == 7 + 4 * 15 == 67
assert batch_fast[:8] == [35, 32, 29, 26, 23, 20, 17, 14] and batch_fast[8:] == batch_fast[:8]
assert sum(batch_fast) / 16 == 24.5
assert batch_slow[:8] == [84, 74, 64, 54, 44, 34, 24, 14] and sum(batch_slow) / 16 == 49
assert round(1000 / call(1)) == 143 and round(8 * 1000 / call(8)) == 571  # most a second can do


def picture(values, name):
    xs = list(range(1, 17))
    return plot(
        ("request", 0, 17),
        ("wait + compute (ms)", 0, 90),
        points=[(x, y) for x, y in zip(xs, values)],
        lines=[line(list(zip(xs, values)), name=name, mark="now")],
    )


step(
    "One at a time, a request every 10 ms: a call takes 7 ms, so each request takes **7 ms**.",
    picture(single_slow, "one by one"),
)
step(
    "A request every 3 ms: the machine does 143 a second, and they come at 333. The 16th takes 7 + 15 × 4 = **67 ms**.",
    picture(single_fast, "one by one"),
)
step(
    "In batches of 8 (a call takes 14 ms), the same traffic: never above **35 ms**, the mean 24.5. It does 571 a second.",
    picture(batch_fast, "batches of 8"),
)
step(
    "In batches of 8 but a request every 10 ms: the first waits 70 ms for the others, **84 ms** in all, the mean 49.",
    picture(batch_slow, "batches of 8"),
)
