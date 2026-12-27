"""A filter on who may read: an engineer's question, and chunks that only managers may read. Filtered
after the search, before it (exact search on what is allowed) and during it (an HNSW walk that passes
through every chunk but keeps only allowed ones), each run on the same 59 made-up chunks.

The graph is built as in `vector-hnsw`, simplified the same way."""

import heapq
import math
import random

from visuals import column, line, plot, point, still

rng = random.Random(928)  # a usual draw, its ringed chunks apart from the others
ALLOWED = [(round(rng.uniform(0.3, 9.7), 1), round(rng.uniform(0.3, 9.7), 1)) for _ in range(45)]
MANAGERS = [(round(rng.gauss(6.6, 0.8), 1), round(rng.gauss(6.4, 0.8), 1)) for _ in range(14)]  # pay bands, cases
CHUNKS = ALLOWED + MANAGERS
MAY_READ = [i < len(ALLOWED) for i in range(len(CHUNKS))]
QUESTION = (6.4, 6.0)  # "how is weekend overtime paid?"
M, EF_BUILD, K = 3, 8, 5
counted = [0]


def dist(a, b):
    counted[0] += 1
    return math.dist(a, b)


def search_layer(graph, q, entries, ef, keep=lambda i: True):
    """The ef nearest chunks that `keep` lets through, found by walking the links of one layer.
    The walk goes through every chunk, kept or not."""
    seen = set(entries)
    todo = [(dist(q, CHUNKS[e]), e) for e in entries]
    heapq.heapify(todo)
    best = [(-d, e) for d, e in todo if keep(e)]
    heapq.heapify(best)
    while todo:
        d, here = heapq.heappop(todo)
        if len(best) >= ef and d > -best[0][0]:
            break
        for e in graph.get(here, []):
            if e not in seen:
                seen.add(e)
                de = dist(q, CHUNKS[e])
                if len(best) < ef or de < -best[0][0]:
                    heapq.heappush(todo, (de, e))
                    if keep(e):
                        heapq.heappush(best, (-de, e))
                        if len(best) > ef:
                            heapq.heappop(best)
    return [e for _, e in sorted((-d, e) for d, e in best)]


def build(chunks):
    layers, entry, levels = [], None, []
    for i, spot in enumerate(chunks):
        level = int(-math.log(1 - rng.random()) / math.log(M))
        levels.append(level)
        while len(layers) <= level:
            layers.append({})
        for layer in range(level + 1):
            layers[layer][i] = []
        if entry is None:
            entry = i
            continue
        top, found = levels[entry], [entry]
        for layer in range(top, level, -1):
            found = search_layer(layers[layer], spot, found, 1)
        for layer in range(min(top, level), -1, -1):
            found = search_layer(layers[layer], spot, found, EF_BUILD)
            most = 2 * M if layer == 0 else M
            layers[layer][i] = found[:M]
            for e in found[:M]:
                layers[layer][e] = sorted(layers[layer][e] + [i], key=lambda n: math.dist(chunks[e], chunks[n]))[:most]
        if level > top:
            entry = i
    return layers, entry


LAYERS, ENTRY = build(CHUNKS)


def hnsw(q, keep=lambda i: True):
    counted[0], here = 0, [ENTRY]
    for layer in range(len(LAYERS) - 1, 0, -1):
        here = search_layer(LAYERS[layer], q, here, 1)
    return search_layer(LAYERS[0], q, here, K, keep), counted[0]


may = MAY_READ.__getitem__
first, after_cost = hnsw(QUESTION)
after = [i for i in first if may(i)]
counted[0] = 0
before = sorted((i for i in range(len(CHUNKS)) if may(i)), key=lambda i: dist(QUESTION, CHUNKS[i]))[:K]
before_cost = counted[0]
during, during_cost = hnsw(QUESTION, keep=may)
exact = sorted((i for i in range(len(CHUNKS)) if may(i)), key=lambda i: math.dist(QUESTION, CHUNKS[i]))[:K]
assert (len(first), len(after), after_cost) == (5, 1, 21)  # 4 of the 5 nearest are managers' only
assert (len(before), before_cost) == (5, 45) and (during, during_cost) == (exact, 29)
ringed = set(first) | set(before)
assert all(math.dist(CHUNKS[i], CHUNKS[j]) >= 0.3 for i in ringed for j in range(len(CHUNKS)) if j != i)
assert min(math.dist(QUESTION, c) for c in CHUNKS) >= 0.4


def left_after(seed):
    """The 59 chunks drawn again from another seed: how many of the 5 nearest the filter leaves."""
    global rng, CHUNKS, LAYERS, ENTRY
    kept = rng, CHUNKS, LAYERS, ENTRY
    rng = random.Random(seed)
    CHUNKS = [(round(rng.uniform(0.3, 9.7), 1), round(rng.uniform(0.3, 9.7), 1)) for _ in range(45)]
    CHUNKS += [(round(rng.gauss(6.6, 0.8), 1), round(rng.gauss(6.4, 0.8), 1)) for _ in range(14)]
    LAYERS, ENTRY = build(CHUNKS)
    left = sum(may(i) for i in hnsw(QUESTION)[0])
    rng, CHUNKS, LAYERS, ENTRY = kept
    return left


# Over 1,000 draws (seeds 0 to 999), the filter leaves 0 or 1 of the 5 in 4 draws out of 5.
lefts = [left_after(seed) for seed in range(1000)]
assert [lefts.count(n) for n in range(6)] == [404, 403, 161, 28, 2, 2]


ACROSS, UP = (4, 9), (3.5, 8.5)  # the part of the plane around the question, so the rings stand apart


def shown(spot):
    """Inside the window and off its edges, so no point sits on an axis."""
    return ACROSS[0] + 0.2 <= spot[0] <= ACROSS[1] - 0.2 and UP[0] + 0.2 <= spot[1] <= UP[1] - 0.2


assert all(shown(CHUNKS[i]) for i in ringed)


def picture(found, dropped=()):
    dots = [
        point(*spot, "may read" if may(i) else "managers only", mark="done" if i in found else ("bad" if i in dropped else None))
        for i, spot in enumerate(CHUNKS)
        if shown(spot)
    ]
    dots.append(point(*QUESTION, "question", mark="now"))
    gaps = [line([QUESTION, CHUNKS[i]], dashed=True) for i in found]
    return plot(("1st number", *ACROSS), ("2nd number", *UP), points=dots, lines=gaps, groups=("may read", "managers only", "question"), equal=True)


still(
    "Around the question; squares are managers' only. After the search: 1 of 5 left; before: 5 for 45; during: 5 for 29.",
    column(picture(after, dropped=[i for i in first if not may(i)]), title="After the search", note="the 5 nearest, then the filter: 1 left"),
    column(picture(before), title="Before the search", note="exact search on the 45 allowed"),
    column(picture(during), title="During the search", note="it walks through all, returns allowed"),
)
