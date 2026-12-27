+++
title = "Language models"
topics = ["Language models"]
overview = "How a language model reads text, writes it, is trained and is made fast"
+++

![A gardener's question on Leafline is cut into tokens, the language model reads them, and writes the answer one token at a time](visuals/lm-map.json)

A language model reads text as tokens and writes text one token at a time. These lessons open it up: what it reads, how each token uses the others, how it writes, how it is trained, and how it answers fast.

- **Reading**: text as tokens, tokens as vectors, and attention between them.
- **Writing**: one token after another, each picked from a score for every token of the vocabulary.
- **Training**: first on a great deal of text, then on examples of the answers wanted.

> **More detail.**
>
> - In an interview you may be asked to explain how such a model works inside, why long texts cost more, or how to adapt one to a company's own answers.
> - Building on a model, with prompts, retrieval and tools, is the next topic, [LLM applications](wiki:llm-applications).

## The gardening app in these lessons

![Leafline's numbers: 50,000 questions a day, of about 40 tokens, 1,000 with the gardener's notes, and answers of about 200 tokens](visuals/lm-leafline.json)

**Leafline** is a made-up app where gardeners ask about their plants and a language model writes the answer. Its numbers are assumptions, chosen so that you can work everything out in your head.

- **A question**: about 30 words, 40 tokens. It is sent with the gardener's notes, their plants and recent messages: 1,000 tokens.
- **An answer**: about 150 words, 200 tokens.
- **Its model**: a vocabulary of 32,000 tokens, and a vector of 2,048 numbers for each.

> **More detail.**
>
> - 50,000 questions a day, 6,000 in the busiest hour, on spring weekend mornings.
> - Most questions are in English, and 1 in 5 is in German.
> - Leafline's own gardeners have written 600 answers, in the voice the app wants: the likely cause first, then one thing to do today.

## The lessons of Language models

- [Tokens and embeddings](wiki:tokens-and-embeddings): how text becomes tokens, ids and vectors, and how the vectors come to mean something.
- [Attention](wiki:attention): how each token takes what it needs from the others, and what that costs on long texts.
- [The transformer](wiki:transformer-block): how attention and a feed-forward layer make a block, how blocks make encoders and decoders, and where the parameters are.
- [Generating text](wiki:generating-text): how a model picks each next token, with temperature, top-k and top-p, and why likely is not true.
- [Making LLMs fast](wiki:llm-inference): the cache of keys and values, the two speeds of writing, batching, fewer bits and guessed tokens.
- [Pretraining and scaling](wiki:pretraining-and-scaling): how a model learns from the next token, what scaling laws say, and what a run needs in tokens, operations, GPUs and memory.
- [Fine-tuning and alignment](wiki:fine-tuning): how a base model is made to answer, with LoRA, preferences and checkable rewards, and what can go wrong.
