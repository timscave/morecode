"""Byte pair encoding on five words, as if they were all the training text: the pair of neighbours
seen most often inside the words becomes one token, again and again. A sixth word, never seen, is
cut by the same merges."""

from collections import Counter

from visuals import records, step

# How often each word appears in the training text, made up. growing is not in it.
WORDS = {"sowing": 6, "sow": 4, "mowing": 3, "weeding": 3, "mow": 2, "growing": 0}


def joined(tokens, pair):
    out, i = [], 0
    while i < len(tokens):
        if tuple(tokens[i : i + 2]) == pair:
            out.append(tokens[i] + tokens[i + 1])
            i += 2
        else:
            out.append(tokens[i])
            i += 1
    return out


def counted(split):
    """Each pair of neighbours inside a word, counted as often as the word appears."""
    pairs = Counter()
    for word, times in WORDS.items():
        for pair in zip(split[word], split[word][1:]):
            pairs[pair] += times
    return pairs


split = {word: list(word) for word in WORDS}
history = []
for _ in range(5):
    pairs = counted(split)
    most = max(pairs.values())
    tied = sorted(p for p, n in pairs.items() if n == most)
    pair = tied[0]  # a tie goes to the pair first in the alphabet
    history.append((pair, most, tied, {w: list(t) for w, t in split.items()}))
    split = {word: joined(tokens, pair) for word, tokens in split.items()}

assert [(p, n) for p, n, _, _ in history] == [
    (("o", "w"), 15), (("i", "n"), 12), (("in", "g"), 12), (("s", "ow"), 10), (("sow", "ing"), 6)
]
assert history[1][2] == [("i", "n"), ("n", "g")]  # the one tie
assert all(len(tied) == 1 for i, (_, _, tied, _) in enumerate(history) if i != 1)
assert split["sowing"] == ["sowing"] and split["growing"] == ["g", "r", "ow", "ing"]
assert split["weeding"] == ["w", "e", "e", "d", "ing"]


def picture(split, now=None):
    rows = [[word, times, "·".join(split[word])] for word, times in WORDS.items()]
    return records(["word", "times", "tokens"], rows, focus="tokens", now=now)


def having(split, piece):
    return [i for i, word in enumerate(WORDS) if piece in split[word]]


step("Five words and how often each is in the training text, and growing, which is not. Each starts as its letters.", picture(history[0][3]))
after = [h[3] for h in history[1:]] + [split]
step("**o·w** is the pair seen most often: 15 times inside the words. It becomes one token, ow.", picture(after[0], now=having(after[0], "ow")))
step(
    "**i·n** and n·g are both seen 12 times. A tie goes to the pair first in the alphabet: in.",
    picture(after[1], now=having(after[1], "in")),
)
step("Then **in·g**, 12 times: ing. Pairs are counted inside a word, never across a space.", picture(after[2], now=having(after[2], "ing")))
step("**s·ow**, 10 times: sow is now one token.", picture(after[3], now=having(after[3], "sow")))
step(
    "**sow·ing**, 6 times: sowing is one token. growing, never seen, is cut by the merges: g·r·ow·ing.",
    picture(after[4], now=[0, 5]),
)
