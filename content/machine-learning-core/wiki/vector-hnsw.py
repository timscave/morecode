"""Exact search against HNSW on 59 made-up job notes: the graph is built as HNSW builds it, and a
question walks down its layers to the nearest note, counting the distances it computes.

Simplified from the paper: vectors of 2 numbers, M = 3 links a note on the upper layers and 6 on the
bottom one, and a new note links to its nearest few, without the rule that prefers links in
different directions."""

import heapq
import math
import random

from visuals import line, plot, point, step

rng = random.Random(6)
NOTES = [(round(rng.uniform(0.3, 9.7), 1), round(rng.uniform(0.3, 9.7), 1)) for _ in range(59)]
M, EF_BUILD = 3, 8
QUESTION = (2.0, 2.0)
counted = [0]


def dist(a, b):
    counted[0] += 1
    return math.dist(a, b)


def search_layer(graph, q, entries, ef):
    """The ef notes nearest to q that a walk along the links of one layer reaches from `entries`,
    and the notes it stood on, in order."""
    seen = set(entries)
    todo = [(dist(q, NOTES[e]), e) for e in entries]
    heapq.heapify(todo)
    best = [(-d, e) for d, e in todo]
    heapq.heapify(best)
    stood = []
    while todo:
        d, here = heapq.heappop(todo)
        if d > -best[0][0]:
            break  # nothing left to try is nearer than the farthest kept
        stood.append(here)
        for e in graph.get(here, []):
            if e not in seen:
                seen.add(e)
                de = dist(q, NOTES[e])
                if len(best) < ef or de < -best[0][0]:
                    heapq.heappush(todo, (de, e))
                    heapq.heappush(best, (-de, e))
                    if len(best) > ef:
                        heapq.heappop(best)
    return [e for _, e in sorted((-d, e) for d, e in best)], stood


def build(notes, rng):
    layers, entry, levels = [], None, []
    for i, spot in enumerate(notes):
        level = int(-math.log(1 - rng.random()) / math.log(M))  # 1 note in 3 goes up a layer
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
            found = search_layer(layers[layer], spot, found, 1)[0]
        for layer in range(min(top, level), -1, -1):
            found = search_layer(layers[layer], spot, found, EF_BUILD)[0]
            most = 2 * M if layer == 0 else M
            layers[layer][i] = found[:M]
            for e in found[:M]:
                layers[layer][e] = sorted(layers[layer][e] + [i], key=lambda n: math.dist(notes[e], notes[n]))[:most]
        if level > top:
            entry = i
    return layers, entry


LAYERS, ENTRY = build(NOTES, rng)
assert [len(layer) for layer in LAYERS] == [59, 21, 9]


def search(q, ef):
    """Down the layers from the entry note: a greedy walk on each upper layer, ef kept on the last."""
    counted[0], here, walks = 0, [ENTRY], []
    for layer in range(len(LAYERS) - 1, -1, -1):
        here, stood = search_layer(LAYERS[layer], q, here, ef if layer == 0 else 1)
        walks.append(stood)
    return here[0], walks, counted[0]


def exact(q):
    return min(range(len(NOTES)), key=lambda i: math.dist(q, NOTES[i]))


answer, walks, spent = search(QUESTION, ef=1)
assert answer == exact(QUESTION) and spent == 24 and [len(w) for w in walks] == [3, 2, 3]

# How often a walk finds the nearest note, over 1,000 questions at random places (seed 1).
places = random.Random(1)
questions = [(places.uniform(0, 10), places.uniform(0, 10)) for _ in range(1000)]
rates = {}
for ef in (1, 8):
    runs = [search(q, ef) for q in questions]
    rates[ef] = (sum(a == exact(q) for (a, _, _), q in zip(runs, questions)) / 1000, sum(c for _, _, c in runs) / 1000)
assert (rates[1][0], round(rates[1][1])) == (0.738, 18) and (rates[8][0], round(rates[8][1])) == (0.966, 26)


def other_graph(seed):
    """How often ef = 8 finds the nearest on a graph of 59 other notes, built from another seed."""
    global NOTES, LAYERS, ENTRY
    kept = NOTES, LAYERS, ENTRY
    rng = random.Random(seed)
    NOTES = [(round(rng.uniform(0.3, 9.7), 1), round(rng.uniform(0.3, 9.7), 1)) for _ in range(59)]
    LAYERS, ENTRY = build(NOTES, rng)
    found = sum(search(q, 8)[0] == exact(q) for q in questions[:200]) / 200
    NOTES, LAYERS, ENTRY = kept
    return found


# 200 other graphs (seeds 10 to 209): about 2 in 3 reach 95%, and a few fall far below. The paper's
# rule for choosing links, left out here, is there to keep such graphs from forming.
others = sorted(other_graph(seed) for seed in range(10, 210))
assert sum(r >= 0.95 for r in others) == 126 and (others[99] + others[100]) / 2 == 0.965 and others[0] == 0.435


def links(graph):
    """The links of a layer as a few lines: each goes out along a link and comes back along another,
    every link once each way (Hierholzer's walk), cut where a line would pass 120 points."""
    out = {n: list(near) for n, near in graph.items()}
    for n, near in graph.items():
        for e in near:
            if n not in out[e]:
                out[e].append(n)
    lines = []
    for start in out:
        if not out[start]:
            continue
        stack, walk = [start], []
        while stack:
            if out[stack[-1]]:
                stack.append(out[stack[-1]].pop())
            else:
                walk.append(stack.pop())
        for i in range(0, len(walk) - 1, 119):
            lines.append(line([NOTES[n] for n in walk[i : i + 120]], dashed=True))
    return lines


def star():
    """Dashed gaps from the question to every note, as one line out and back."""
    spots = [QUESTION]
    for spot in NOTES:
        spots += [spot, QUESTION]
    return line(spots, dashed=True)


def picture(layer=None, upto=0, lines=(), done=False):
    on = LAYERS[layer] if layer else {}
    dots = [point(*spot, mark="done" if done and i == answer else ("open" if i in on else None), label="entry" if i == ENTRY and layer else None) for i, spot in enumerate(NOTES)]
    dots.append(point(*QUESTION, label="question", mark="now"))
    path = [n for walk in walks[:upto] for n in walk]
    path = [n for i, n in enumerate(path) if i == 0 or n != path[i - 1]]
    way = [line([NOTES[n] for n in path], mark="now")] if len(path) > 1 else []
    return plot(("1st number", 0, 10), ("2nd number", 0, 10), points=dots, lines=way + list(lines), equal=True)


step("59 job notes and a question, as made-up vectors. Exact search computes all 59 distances.", picture(lines=[star()]))
step("HNSW's top layer: 9 notes (ringed), linked to near ones. The walk starts at the entry note.", picture(layer=2, lines=links(LAYERS[2])))
step("It steps to the linked note nearest the question, until none is nearer. Down a layer: 21 notes.", picture(layer=1, upto=2, lines=links(LAYERS[1])))
step("The bottom layer holds all 59, with up to 6 links each. The same walk, from where it stopped.", picture(layer=0, upto=3, lines=links(LAYERS[0])))
step(f"It stops at the nearest note, after {spent} distances instead of 59.", picture(layer=0, upto=3, done=True))
