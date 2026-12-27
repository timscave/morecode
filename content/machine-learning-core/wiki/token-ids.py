"""A gardener's question, cut into tokens by a byte pair encoding trained here on 40 of Leafline's
questions, each token's id, and the row of the embedding table that the id picks."""

import random
import re
from collections import Counter

from visuals import records, step

QUESTIONS = [
    "Why are my tomato leaves yellow?", "How often should I water the basil?",
    "When can I plant the beans outside?", "Why does my pepper have brown spots?",
    "Is it too cold for the seedlings tonight?", "How deep should I sow the carrots?",
    "Why is my mint taking over the bed?", "Should I water the tomatoes in the morning?",
    "Why is the basil black after the frost?", "Why are my seedlings falling over?",
    "How much sun do the peppers need?", "Why does my courgette have flowers but no fruit?",
    "When should I pick the beans?", "Why is the soil in the bed dry after one day?",
    "Can I grow basil inside in the winter?", "Why do my tomato plants have curled leaves?",
    "How often should I feed the peppers?", "What is eating the leaves of my lettuce?",
    "Is it too late to sow the peas?", "Why does my basil wilt in the afternoon?",
    "Should I cover the beds before the frost?", "How do I keep the soil wet in the summer?",
    "Why are the leaves of my beans pale?", "When should I move the seedlings outside?",
    "Why did my tomatoes split after the rain?", "How much water do the carrots need?",
    "Can I plant mint and basil in one pot?", "Why are the leaves yellow between the veins?",
    "Why is my lettuce bitter in the summer?", "How often should I water the seedlings?",
    "Why do my peppers drop their flowers?", "Is the morning sun enough for the tomatoes?",
    "When should I plant the garlic?", "Why are the tips of the leaves brown?",
    "How do I stop the slugs on my lettuce?", "Should I pick the flowers off the basil?",
    "Why are my tomato plants tall and thin?", "How often should I water the tomatoes in the summer?",
    "Why do the seedlings wilt in the sun?", "Why are the leaves of my peppers curled?",
]
MERGES = 244  # 256 bytes + 244 merges: a vocabulary of 500 tokens
# A word with the space before it, or one sign: merges never cross from one word to the next.
WORD = re.compile(r" ?[A-Za-z]+| ?[^A-Za-z\s]")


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


def train(texts, merges):
    """Byte pair encoding: join the pair of neighbours seen most often, again and again. A tie goes
    to the pair first in the alphabet."""
    words = Counter(word for text in texts for word in WORD.findall(text))
    split = {word: list(word) for word in words}
    learned = []
    for _ in range(merges):
        pairs = Counter()
        for word, times in words.items():
            for pair in zip(split[word], split[word][1:]):
                pairs[pair] += times
        most = max(pairs.values())
        pair = min(p for p, n in pairs.items() if n == most)
        learned.append(pair)
        split = {word: joined(tokens, pair) for word, tokens in split.items()}
    return learned


def cut(text, learned):
    """New text: each word from its bytes, with the merges replayed in the order they were learned."""
    tokens = []
    for word in WORD.findall(text):
        pieces = list(word)
        for pair in learned:
            pieces = joined(pieces, pair)
        tokens += pieces
    return tokens


assert all(text.isascii() for text in QUESTIONS)  # so one letter is one byte
learned = train(QUESTIONS, MERGES)
VOCABULARY = {chr(b): b for b in range(256)} | {a + b: 256 + n for n, (a, b) in enumerate(learned)}
assert len(VOCABULARY) == 500

QUESTION = "Why are my courgettes wilting?"
assert QUESTION not in QUESTIONS
tokens = cut(QUESTION, learned)
ids = [VOCABULARY[t] for t in tokens]
assert tokens == ["Why", " are", " my", " courgett", "es", " wilt", "ing", "?"]
assert ids[-1] == ord("?") == 63 and min(ids[:-1]) >= 256

rng = random.Random(666)  # the table's numbers are made up: a trained model learns its own
TABLE = {i: [round(rng.uniform(-1, 1), 1) for _ in range(3)] for i in sorted(set(ids))}
shown = [t.replace(" ", "␣") for t in tokens]
SPLIT = [3, 4, 5, 6]


def vector(i):
    return " ".join(f"{v:.1f}".replace("-", "−") for v in TABLE[i])


def picture(with_ids, with_vectors, now=None):
    rows = [[t, i if with_ids else "?", vector(i) if with_vectors else "?"] for t, i in zip(shown, ids)]
    return records(["token", "id", "vector"], rows, focus="vector" if with_vectors else "id" if with_ids else "token", now=now)


step(
    f"The question “{QUESTION}”, cut into {len(tokens)} tokens. ␣ is a space, kept with the word after it.",
    picture(False, False),
)
step(
    "Each token is a number, its **id**. ? is 63, its byte; tokens learned by merging are 256 and up.",
    picture(True, False),
)
step(
    "Common words are one token each. Rarer ones are pieces: courgettes is 2 tokens, wilting 2.",
    picture(True, False, now=SPLIT),
)
step(
    "Each id picks its row of the **embedding table**: a vector the model learns. 3 made-up numbers here.",
    picture(True, True),
)
