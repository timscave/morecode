"""What a model does not see in its tokens: the letters of a word, and the same question in a
language its tokenizer was not trained on. The tokenizer is the one of `token-ids`, trained here on
40 of Leafline's questions in English."""

import re
from collections import Counter

from visuals import column, records, still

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


learned = train(QUESTIONS, MERGES)
VOCABULARY = {chr(b): b for b in range(256)} | {a + b: 256 + n for n, (a, b) in enumerate(learned)}
assert len(VOCABULARY) == 500


def ids(text):
    return [VOCABULARY[t] for t in cut(text, learned)]


WORDS = [" seedlings", " courgettes"]
got = {word: ids(word) for word in WORDS}
assert [len(got[w]) for w in WORDS] == [1, 2]

ENGLISH = "When should I plant the peas?"
GERMAN = "Wann soll ich die Erbsen pflanzen?"  # the same question
assert ENGLISH not in QUESTIONS and all(t.isascii() for t in (ENGLISH, GERMAN))
english, german = len(ids(ENGLISH)), len(ids(GERMAN))
assert len(ENGLISH.split()) == len(GERMAN.split()) == 6 and (english, german) == (7, 25)

still(
    f"The model gets ids, not letters. A tokenizer trained on English questions cuts “{ENGLISH}” into "
    f"{english} tokens and the same in German into {german}.",
    column(
        records(
            ["word", "letters", "ids it gets"],
            [[w.replace(" ", "␣"), len(w.strip()), " ".join(map(str, got[w]))] for w in WORDS],
            focus="ids it gets",
        ),
        title="Letters",
    ),
    column(
        records(["language", "words", "tokens"], [["English", 6, english], ["German", 6, german]], focus="tokens", now=1),
        title="One question, two languages",
    ),
)
