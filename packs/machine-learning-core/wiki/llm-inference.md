+++
title = "Making LLMs fast"
topics = ["Language models"]
order = 5
+++

![Writing “Cover it now.” after “frost hit basil”: without a cache every round works out every token's keys and values again, 18 in 4 rounds; with one, 6, and the rest is read](visuals/infer-cache.json)

While a model writes, the keys and values of the tokens it has read don't change, as the causal mask keeps tokens from seeing later ones. A **KV cache** keeps them, for each layer and each head. Each round then works out only the newest token's, but still reads all the others.

- **Without**: 3 + 4 + 5 + 6 = 18 tokens worked through in 4 rounds. For [Leafline](wiki:language-models#the-gardening-app-in-these-lessons)'s 1,000 tokens of notes and 200 of answer, 219,900.
- **With**: 6, and for Leafline 1,199: the notes once, then one token a round.
- **Only K and V**: a token's query is used once, in its own round, so it isn't kept.
- **Still reading**: the 200th token of an answer reads the keys and values of all 1,199 before it.

> **More detail.**
>
> - The cache gives the same result as working through the whole text again. It saves work, not quality.
> - The last token written is never read back by the model, so 1,000 + 199 tokens are worked through, not 1,200.

## How big the cache gets

![236 MB of cache for one answer of 1,200 tokens, 23.6 GB for 100 at once, against 2.55 GB of weights; with 4 shared key and value heads, 5.9 GB](visuals/infer-size.json)

The cache holds a key and a value for each layer, each head and each token read so far. In Leafline's model that is 2 × 24 layers × 16 heads × 128 numbers of 2 bytes: 196,608 bytes a token, and 236 MB for an answer of 1,200 tokens.

- **One answer**: 1,200 × 196,608 bytes = 236 MB. At the full 4,096 tokens, 805 MB.
- **100 at once**: 23.6 GB, more than 9 times the 2.55 GB of the weights.
- **Grouped-query attention**: 4 key and value heads, each shared by 4 of the 16 query heads, a quarter of the cache: 5.9 GB for 100.
- **So** how many answers a GPU writes at once is set by the cache's memory more than by the weights.

> **More detail.**
>
> - Leafline's model has a key and value head for each query head. The variant with 4 is assumed, and would need training or, as the paper "GQA" (2023) does, more training with 5% of the first training's compute.
> - That paper reports quality close to multi-head attention, at a speed close to multi-query attention: one key and value head shared by all.
> - The paper on PagedAttention, "Efficient Memory Management for Large Language Model Serving with PagedAttention" (2023), stores the cache in blocks taken as an answer grows, not 4,096 tokens' worth at its start.

## Two speeds

![The first token: 25.47 ms of computing against 2.74 ms of reading memory; each next token: 0.03 ms of computing against 2.74 ms of reading](visuals/infer-speeds.json)

The **time to first token** is mostly the work on the 1,000 tokens of notes, all at once, so computing is the limit. The **time per output token** is one token's work, but all the weights are read from memory again, so reading is the limit.

- **First token**: 2 × 1,273,595,904 × 1,000 operations, a multiply and an add per parameter and token: 25.47 ms at an assumed 100 TFLOP/s.
- **Next token**: 2.55 billion operations, 0.03 ms, but 2.74 ms to read 2.55 GB of weights and 0.2 GB of cache at an assumed 1 TB/s.
- **The condition**: this GPU computes 100 operations in the time it reads a byte, and 16-bit weights give about 1 per byte for each token in the step. From about 100 tokens at once, computing is the limit.
- **So**: answers written together share one reading of the weights, and the first token gets faster with fewer tokens to work through.

> **More detail.**
>
> - The GPU's two speeds are round numbers, assumed, and real work reaches only a part of either. The times are floors: 200 tokens take at least 0.55 s, and the queue comes on top. Measure the slow requests too, by [percentiles](wiki:model-serving#a-requests-50-ms).
> - The attention scores add about 8% to the first token's computing at 1,000 tokens, and more on longer texts.
> - Each answer reads its own cache: 100 answers of 1,200 tokens read 23.6 GB of it a step, so a big batch is held back by memory again.

## Batches that change at every step

![Six made-up requests and room for 3: a fixed batch keeps D, E and F waiting until A's 6 tokens are done and ends at step 10; continuous batching lets each take a free place and ends at step 7](visuals/infer-batch.json)

A fixed batch starts together and ends with its longest answer, so a place freed early stays empty and new requests wait. **Continuous batching** decides who is in the batch at every step: a finished answer leaves, and a waiting request takes its place.

- **Fixed**: done at step 10. 10 of 30 places stay empty, and D, E and F wait 5, 4 and 3 steps.
- **Continuous**: done at step 7. 1 of 21 places stays empty, and D, E and F wait 1, 1 and 2 steps.
- **Arrival to last token**, waiting counted: 32 ÷ 6 = 5.3 steps on average for the fixed batch, 24 ÷ 6 = 4 for continuous batching.
- **Why it matters for Leafline**: answers differ in length, from a few tokens to hundreds.

> **More detail.**
>
> - Continuous batching is from "Orca: A Distributed Serving System for Transformer-Based Generative Models" (2022), which calls it iteration-level scheduling.
> - The requests are made up. A step is assumed to take the same time with 1, 2 or 3 answers, which holds while reading the weights is the limit.
> - A request that joins needs its notes worked through first. Servers fit that into the steps, which the picture leaves out.
> - Batching for any model, and how long to wait for a batch to fill, is in [Serving models](wiki:model-serving#one-at-a-time-or-in-batches).

## Fewer bits

![Leafline's weights take 2.55 GB at 16 bits, 1.27 GB at 8 and 0.64 GB at 4; OPT-1.3B's perplexity is 14.63 at 16 bits, 15.47 at 4 bits with GPTQ, and 48.17 rounded plainly](visuals/infer-bits.json)

A weight stored in 8 bits instead of 16 takes half the memory, and in 4 bits a quarter, so more answers fit and each token reads less. What it costs in quality depends on the method and the model, and is measured, not assumed.

- **Memory**: Leafline's weights take 2.55 GB, 1.27 GB and 0.64 GB, plus a little for the scales.
- **Measured on a model of about its size**: OPT-1.3B's perplexity, lower is better, is 14.63 at 16 bits and 15.47 at 4 bits with GPTQ.
- **Rounded plainly** to 4 bits, the same model gets 48.17: more than 3 times as high.
- **Speed**: each next token reads fewer bytes, when the GPU has kernels for those bits.

> **More detail.**
>
> - Perplexity is e to the power of the mean log loss of the next token, on text the model was not trained on. The numbers are from Table 3 of "GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers" (2022), on WikiText2. At 3 bits GPTQ got 20.97.
> - "LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale" (2022) reports no loss of quality at 8 bits, on models up to 175 billion parameters.
> - Leafline would measure on its own questions, as a paper's text is not a gardener's. Fewer bits for any model, and other ways to a smaller one, are in [Serving models](wiki:model-serving#smaller-models).

## Guess and check

![A small model guesses 5 tokens; the large one scores them in one pass; ␣the, ␣basil and ␣with are kept, ␣a is not, and the large model draws ␣fleece: 4 tokens from one pass](visuals/infer-guess.json)

While reading the weights is the limit, the large model checks 5 tokens in about the time of 1. In **speculative decoding** a small model guesses a few tokens, and the large one checks them in one pass, by a rule that keeps its own shares.

- **The rule**: a guess is kept if the large model's share p is at least the small one's q, else with chance p ÷ q. At the first not kept, the large model draws its own token.
- **The same text**: the tokens come from the large model's shares, exactly. The source checks it on 200,000 draws.
- **A gain**: with 4 guesses in 5 kept and a small model 10 times as fast, 3.69 tokens a pass, 2.46 times as fast.
- **A loss**: with 3 in 10 kept, 0.95 times: slower than the large model alone.

> **More detail.**
>
> - The rule and the gain are from "Fast Inference from Transformers via Speculative Decoding" (2023): with 5 guesses, (1 − α⁶) ÷ (1 − α) tokens a pass, α being the chance that a guess is kept.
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
> - vLLM's automatic prefix caching reuses the cache of a prompt's start only while it is the same token for token, and speeds up the first token, not the ones after (its documentation, December 2026).
> - So Leafline puts what stays the same, its instructions and a gardener's notes, before the question, not after.
