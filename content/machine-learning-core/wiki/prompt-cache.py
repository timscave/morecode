"""The unchanged start of a prompt is cached and costs less. Cost is counted in input tokens, at the
full rate of one token, so the ratios are what the two providers' pages of prompt caching gave in
December 2026: a write 1.25 times, a read 0.1 times (some models less). Output tokens are not counted."""

from visuals import bars, step

START, REST = 1_500, 2_000 + 40  # instructions and tools; five chunks of 400 and the question
WRITE, READ = 1.25, 0.1
DAY = 6_000  # questions

plain = START + REST
first = START * WRITE + REST
again = START * READ + REST
assert (plain, first, again) == (3_540, 3_915, 2_190) and round(again / plain, 2) == 0.62
# written once, read once, against two uncached: the providers' own example, 1.35 against 2
assert (WRITE + READ, 2) == (1.35, 2)


def costs(start, rest, mark, base, unit=1, digits=0, suffix=""):
    """The cost with no cache first, as the same reference in every step, then three bars, in input
    tokens at the full rate (or in millions of them). The bars share a scale, the longest of the
    step's, so the reference is the longest unless a write makes the total longer than it."""
    text = lambda v: f"{v / unit:,.{digits}f}{suffix}"
    return bars(
        ("No cache", base, text(base), None),
        ("Start", start, text(start), "file", mark),
        ("Chunks, question", rest, text(rest), "person"),
        ("Total", start + rest, text(start + rest), None, mark),
    )


step("Without a cache every request pays for all 3,540 input tokens at the full rate.", costs(START, REST, None, plain))
step("Request 1, cache on: the start is written to it, at 1.25 times: 1,875 of 3,915.", costs(START * WRITE, REST, "now", plain))
step("Request 2, same start: it is read at 0.1 times, 150. The rest changes each time. 2,190: 62%.", costs(START * READ, REST, "done", plain))
step("Request 3: the time is added to the first line. The start differs, so it is written again.", costs(START * WRITE, REST, "bad", plain))
step("The time goes after the question instead. The start matches again: read, 2,190.", costs(START * READ, REST, "done", plain))

# a day, if each request comes within the cache's life of the one before
no_cache = DAY * plain
cached = START * WRITE + (DAY - 1) * START * READ + DAY * REST
assert no_cache == 21_240_000 and round(cached) == 13_141_725 and round(cached / no_cache, 2) == 0.62
step(
    "A day of 6,000 questions with no cache: 21.24 million input tokens at the full rate.",
    costs(DAY * START, DAY * REST, None, no_cache, 1e6, 2, " M"),
)
step(
    "With the start read for every question but the first: 13.14 million, 62% of 21.24.",
    costs(START * WRITE + (DAY - 1) * START * READ, DAY * REST, "done", no_cache, 1e6, 2, " M"),
)
