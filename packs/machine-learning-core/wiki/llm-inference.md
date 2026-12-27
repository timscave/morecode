+++
title = "Making LLMs fast"
topics = ["Language models"]
order = 5
+++

![Writing “Cover it now.” after “frost hit basil”: without a cache every round works out every token's keys and values again, 18 in 4 rounds; with one, 6, and the rest is read](visuals/infer-cache.json)

While a model writes, the keys and values of the tokens it has read don't change, as the causal mask keeps tokens from seeing later ones. A **KV cache** keeps them, for each layer and each head. Each round then works out only the newest token's, but still reads all the others.

- **Without**: every round works through the whole text again. For [Leafline](wiki:language-models#the-gardening-app-in-these-lessons)'s question, notes and answer that is 219,900 tokens, against 1,199 with a cache.
- **With**: the question and notes once, 1,000 tokens, then one token a round.
- **Only K and V**: a token's query is used once, in its own round, so it isn't kept.
- **Still reading**: the 200th token of an answer reads the keys and values of all 1,199 before it.

> **More detail.**
>
> - The cache gives the same result as working through the whole text again. It saves work, not quality.
> - The last token written is never read back by the model, so 1,000 + 199 tokens are worked through, not 1,200.

## How big the cache gets

![236 MB of cache for one answer of 1,200 tokens, 23.6 GB for 100 at once, against 2.55 GB of weights; with 4 shared key and value heads, 5.9 GB](visuals/infer-size.json)

The cache holds a key and a value for each layer, each head and each token read so far. In Leafline's model that is 2 × 24 layers × 16 heads × 128 numbers of 2 bytes: 196,608 bytes a token, and 236 MB for an answer of 1,200 tokens.

- **One answer**: 236 MB for 1,200 tokens, 805 MB at the full context.
- **100 answers at once**, an app 100 times as busy: 23.6 GB, far more than the weights.
- **Grouped-query attention**: 4 key and value heads, each shared by 4 query heads, make a quarter of the cache: 5.9 GB.
- **So** how many answers a GPU writes at once is set by the cache's memory more than by the weights.

> **More detail.**
>
> - Leafline's model has a key and value head for each query head. The variant with 4 is assumed, and would need training or, as the paper "GQA" (2023) does, more training with 5% of the first training's compute.
> - That paper reports quality close to multi-head attention, at a speed close to multi-query attention: one key and value head shared by all.
> - The paper on PagedAttention, "Efficient Memory Management for Large Language Model Serving with PagedAttention" (2023), stores the cache in blocks taken as an answer grows, not 4,096 tokens' worth at its start.

## Two speeds

![On one scale: the first token takes about 25 ms of computing against 2.74 ms of reading memory; each next token 0.03 ms of computing against 2.74 ms of reading; 100 answers at once 2.55 ms of computing against 22.21 ms of reading](visuals/infer-speeds.json)

The **time to first token** is mostly the work on the 1,000 tokens of question and notes, all at once, so computing is the limit. The **time per output token** is one token's work, but all the weights and the cache are read from memory again, so reading is the limit.

- **First token**: about 2.5 trillion operations, a multiply and an add per parameter and token: about 25 ms on a GPU assumed to do 100 trillion a second.
- **Next token**: 0.03 ms of computing, but 2.74 ms to read the weights and the cache again from memory, at an assumed 1 TB/s.
- **The condition**: this GPU does 100 operations in the time it reads a byte, and a pass does about 1 per byte of weights for each token. So a pass of 100 tokens or more, a long prompt, is limited by computing. In writing, each answer also reads its own cache, and reading stays the limit.
- **So**: answers written together share one reading of the weights, and the first token gets faster with fewer tokens to work through.

> **More detail.**
>
> - The GPU's two speeds are round numbers, assumed, and real work reaches only a part of either. The times are floors: 200 tokens take at least 0.55 s, and the queue comes on top. Measure the slow requests too, by [percentiles](wiki:model-serving#a-requests-50-ms).
> - The first token's count leaves out the attention scores, about 4% more with the mask, and counts the table's scoring of the next token at all 1,000 places, where only the last needs it, about 5% too much. Its reading includes writing the cache.
> - Each answer reads its own cache: 0.197 ms of reading for 0.0255 ms of computing, so more answers never make computing the limit.
> - A step of 100 answers reads for 22.21 ms and computes for 2.55 ms, as in the picture.

## Batches that change at every step

![Six made-up requests and room for 3: a fixed batch keeps D, E and F waiting until A's 6 tokens are done and ends at step 10; continuous batching lets each take a free place and ends at step 7](visuals/infer-batch.json)

A fixed batch starts together and ends with its longest answer, so a place freed early stays empty and new requests wait. **Continuous batching** decides who is in the batch at every step: a finished answer leaves, and a waiting request takes its place.

- **Fixed**: the last answer ends at step 10, and 10 of the 30 places stay empty.
- **Continuous**: the last answer ends at step 7, and 1 of the 21 places stays empty.
- **Arrival to last token**, waiting counted: 5.3 steps on average for the fixed batch, 4 for continuous batching.
- **Why it matters for Leafline**: answers differ in length, from a few tokens to hundreds.

> **More detail.**
>
> - Continuous batching is from "Orca: A Distributed Serving System for Transformer-Based Generative Models" (2022), which calls it iteration-level scheduling.
> - The requests are made up, and a step is assumed to take the same time however many answers it has. With Leafline's numbers one answer reads for 2.74 ms and three for 3.14 ms, as each reads its own cache.
> - A request that joins needs its notes worked through first. Servers fit that into the steps, which the picture leaves out.
> - Batching for any model, and how long to wait for a batch to fill, is in [Serving models](wiki:model-serving#one-at-a-time-or-in-batches).

## Fewer bits

![Leafline's weights take 2.55 GB at 16 bits, 1.27 GB at 8 and 0.64 GB at 4; in one paper, OPT-1.3B's perplexity is 14.63 at 16 bits, 15.47 at 4 bits with GPTQ, and 48.17 rounded plainly](visuals/infer-bits.json)

A weight stored in 8 bits instead of 16 takes half the memory, and in 4 bits a quarter, so more answers fit and each token reads less. What it costs in quality depends on the method and the model, and is measured, not assumed.

- **Memory**: Leafline's weights take 2.55 GB, 1.27 GB and 0.64 GB, plus a little for the scales, a number kept with each group of weights.
- **Measured on a model of about its size**: OPT-1.3B's perplexity, how unsure it is of the next token (lower is better), goes from 14.63 to 15.47 at 4 bits with GPTQ, which picks the rounded weights to lose less.
- **Rounded plainly** instead, it gets 48.17. That is one model's result: OPT-2.7B goes from 12.47 to 16.92.
- **Speed**: each next token reads fewer bytes, when the GPU has kernels for those bits.

> **More detail.**
>
> - Perplexity is e to the power of the mean log loss of the next token, on a held-out text, here WikiText2; [Pretraining and scaling](wiki:pretraining-and-scaling) works one out by hand.
> - The numbers are from Table 3 of "GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers" (2022). At 3 bits GPTQ got 20.97.
> - "LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale" (2022) reports no loss of quality at 8 bits, on models up to 175 billion parameters, with its handling of outlier values.
> - Leafline would measure on its own questions, as a paper's text is not a gardener's. Fewer bits for any model, and other ways to a smaller one, are in [Serving models](wiki:model-serving#smaller-models).

## Guess and check

![A small model guesses 5 tokens; the large one scores them in one pass; ␣the, ␣basil and ␣with are kept, ␣a is not, and the large model draws ␣fleece: 4 tokens from one pass](visuals/infer-guess.json)

While reading the weights is the limit, the large model checks 5 tokens in about the time of 1. In **speculative decoding** a small model guesses a few tokens, and the large one checks them in one pass, by a rule that keeps its own shares.

- **The rule**: a guess is kept if the large model's share p is at least the small one's q, else with chance p ÷ q. At the first not kept, the large model draws its own token.
- **The same text**: the tokens come from the large model's shares, exactly, in exact arithmetic. The source checks it on 200,000 draws.
- **A gain**: with each guess kept with a chance of 0.8 and a small model 10 times as fast, 2.46 times as fast overall.
- **A loss**: at a chance of 0.3, 0.95 times: slower than the large model alone.

> **More detail.**
>
> - The rule and the gain are from "Fast Inference from Transformers via Speculative Decoding" (2023): with 5 guesses, (1 − α⁶) ÷ (1 − α) tokens a pass, α being the chance that a guess is kept.
> - At α = 0.8 that is 3.69 tokens for each pass of the large model.
> - Guesses are kept most where the text is predictable, such as a JSON form or words copied from the notes.
> - At T = 0 the rule keeps a guess when it is the large model's likeliest token.

## Where the time goes

![What is slow, and what to try first: a slow first token, a prefix cache; slow next tokens, fewer bits or guesses; few answers fit, a smaller cache; places empty, continuous batching](visuals/infer-first.json)

Measure first: the time to the first token, the time per token after it, and how many answers run at once. Each points to its own fix.

- **Slow first token**: long notes worked through again with every question. A **prefix cache** keeps the keys and values of a start already read.
- **Slow next tokens**: fewer bits to read, or guesses checked in one pass.
- **Few answers fit**: the cache fills memory. Shared keys and values, a cache in fewer bits, or memory taken in blocks.
- **Places empty**: continuous batching.

> **More detail.**
>
> - vLLM's automatic prefix caching reuses the cache of a prompt's start only while it is the same token for token, and speeds up the first token, not the ones after (its documentation, checked December 2026).
> - So Leafline puts what stays the same, its instructions and a gardener's notes, before the question, not after, as for [a provider's cache](wiki:prompts-and-context#the-cached-start).
