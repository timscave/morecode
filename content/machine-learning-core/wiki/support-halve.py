"""Kettlebay's model bill a day, step by step: the cached start, a shorter history, no model for parcel tracking, and
a small model for simple questions, which the errors it may add outweigh. Sizes, prices and shares are assumptions."""

from visuals import bars, column, still

# Kettlebay's assumed conversation, as first built: 4 turns. A turn reads the start (instructions 1,500 and tools
# 500), the customer's orders 400, 4 help chunks of 300 and the message 50, and every earlier turn whole (its chunks,
# message and answer: 1,500), and writes an answer of 250. Assumed prices, in euros a million tokens: 3 read, 0.30 read
# from the cache, 3.75 written to it, 15 written by the model (the ratios of the providers' pages in prompts-and-context).
START, ORDERS, CHUNKS, MESSAGE, ANSWER, TURNS, DAY = 2_000, 400, 1_200, 50, 250, 4, 8_000
READ, CACHED, CACHE_WRITE, WRITTEN = 3, 0.3, 3.75, 15
WRITES = 24 * 60 // 5  # the start is written again at most once each 5 minutes: 288 a day


def per_chat(kept, cache, price=1.0):
    """Euros for one conversation; `kept` is how much of each earlier turn is read again."""
    start = TURNS * START * (CACHED if cache else READ)
    rest = sum(ORDERS + CHUNKS + MESSAGE + (t - 1) * kept for t in range(1, TURNS + 1)) * READ
    return price * (start + rest + TURNS * ANSWER * WRITTEN) / 1e6


writes = WRITES * START * CACHE_WRITE / 1e6
assert round(writes, 2) == 2.16
WHOLE, SHORT = CHUNKS + MESSAGE + ANSWER, MESSAGE + ANSWER  # an earlier turn with its chunks, or only its words
TRACKING = 2_000  # 1 chat in 4 is the tracking button, answered from the carrier's status without a model
SIMPLE, SMALL = 1_200, 0.1  # other simple chats (help pages), and the small model's price against the large one's

base = DAY * per_chat(WHOLE, False)
cached = DAY * per_chat(WHOLE, True) + writes
short = DAY * per_chat(SHORT, True) + writes
no_model = (DAY - TRACKING) * per_chat(SHORT, True) + writes
small = (DAY - TRACKING - SIMPLE) * per_chat(SHORT, True) + SIMPLE * per_chat(SHORT, True, SMALL) + writes * (1 + SMALL)
assert [round(v, 2) for v in (base, cached, short, no_model, small)] == [686.40, 515.76, 342.96, 257.76, 211.97]

# Alone, against the first build: the cached start and the shorter history cut different tokens, so they add (21,600
# millionths of a euro each, of 85,800); a step that removes whole chats takes its share of what is left.
alone = [round(100 * (base - DAY * per_chat(WHOLE, True)) / base, 1), round(100 * (base - DAY * per_chat(SHORT, False)) / base, 1), 25.0]
assert alone == [25.2, 25.2, 25.0] and round(100 * (1 - no_model / base)) == 62

# Caching each turn's end too (a fold of the page): turn t reads the prompt of turn t − 1 from the cache and writes
# what is new to it, if the next message comes within the cache's life; it loses nothing, against a shorter history.
prompt = [START + ORDERS + CHUNKS + MESSAGE + (t - 1) * WHOLE for t in range(1, TURNS + 1)]
new = [prompt[0] - START] + [prompt[t] - prompt[t - 1] for t in range(1, TURNS)]
before = [START] + prompt[:-1]
every_turn = DAY * (sum(b * CACHED + n * CACHE_WRITE for b, n in zip(before, new)) + TURNS * ANSWER * WRITTEN) / 1e6
assert prompt == [3_650, 5_150, 6_650, 8_150] and round(every_turn, 2) == 346.38 and round(every_turn + writes, 2) == 348.54

# The small model's risk, from 120 simple test chats answered by both: 6 the large one got right and the small one
# wrong, 2 the other way. Exact two-sided McNemar p = 2 × (1 + 8 + 28) / 256 = 0.29. If it is really 4 worse in 120,
# 1,200 chats a day at €10 a wrong answer cost €400 a day, against €46 it saves.
assert round(2 * (1 + 8 + 28) / 256, 2) == 0.29 and round(SIMPLE * 4 / 120 * 10) == 400 and round(no_model - small) == 46

still(
    "Assumed: €686 a day becomes €258 in three steps; a small model would save €46 and risk €400.",
    column(
        bars(
            ("first build", round(base), f"€{base:.0f}", "server"),
            ("cached start", round(cached), f"€{cached:.0f}", "cache"),
            ("shorter history", round(short), f"€{short:.0f}", "file"),
            ("no model: tracking", round(no_model), f"€{no_model:.0f}", "phone", "now"),
            ("small model too", round(small), f"€{small:.0f}", "server", None),
        ),
        title="The model's bill a day",
    ),
)
