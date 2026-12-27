+++
title = "Attention"
topics = ["Language models"]
order = 2
+++

![A recurrent network passes one state from word to word, so basil has been passed on twice by the end; with attention the last word looks at every word directly](visuals/attn-why.json)

A [recurrent network](wiki:recurrent-networks) reads a question one word at a time and passes one state on, so the end of a long question has to hold all of it. **Attention** keeps a vector for every token, and lets each token take what it needs from the others directly.

- **One state**: by the last word, basil has been passed on twice, mixed with everything read since.
- **A look at every token**: frost reaches basil in one step, however far back it is.
- **Side by side**: in training, all the tokens of a text are worked on at once, not one after another, which suits GPUs.

> **More detail.**
>
> - Attention was first added to recurrent networks, for translation. The transformer, [the next lesson](wiki:transformer-block), kept the attention and dropped the recurrence.
> - What a token takes from the others is a weighted average of their values. The weights are what this lesson draws.

## Who “it” is

![The query of “it” is scored against the keys of the 6 tokens up to it in “frost hit basil so cover it”; softmax gives basil 0.77 and frost 0.10, and “it” takes mostly basil's value](visuals/attn-it.json)

Each token sends a **query**, and each token answers with a **key**: a query times a key is a score, how well the two match. Softmax turns a token's scores into weights, and its new vector is the weighted sum of the tokens' **values**.

- **Query**: what the token looks for. “it” looks for what it stands for.
- **Key**: what a token can be found by. basil's key matches the query of “it” best, with a score of 3.
- **Value**: what a token gives once found. “it” takes 0.77 of basil's value.
- **Self-attention**: the queries, keys and values all come from the same text.

> **More detail.**
>
> - The scores here are made up. A trained model learns its own, and what “it” means is spread over many heads and layers.
> - Softmax is the one of [logistic regression with several classes](wiki:logistic-regression#more-than-two-classes): e to the power of each score, divided by their sum.

## Query, key and value

![Made-up queries and keys of 4 numbers for frost, kills and basil: kills against frost scores 2, and Q × Kᵀ gives all 9 scores](visuals/attn-qkv.json)

Each token's vector is multiplied by three matrices learned in training, which gives its query, its key and its value. The queries of all the tokens, one per row, make Q, and Q × Kᵀ scores every pair at once.

- **Small numbers**: 4 numbers each here, made up. In Leafline's model a head's have 128.
- **One score**: kills against frost, 1 + 1 − 2 + 2 = 2.
- **All of them**: 3 tokens give 9 scores, and n tokens n × n.

> **More detail.**
>
> - Kᵀ is K turned on its side, so that a row of Q meets a column of Kᵀ.
> - In Leafline's model, each of the three matrices of a head is 2,048 × 128: a token's vector in, 128 numbers out.

## The formula

![The scores divided by √4 = 2 and turned into weights by softmax, and the weights times V; on random vectors, the spread of q·k is 11.3 at dₖ = 128 unless divided](visuals/attn-formula.json)

The scores are divided by √dₖ, turned into weights row by row by softmax, and the weights multiply the values. That is all of one head's attention.

$$
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{Q K^T}{\sqrt{d_k}}\right) V
$$

Here Q, K and V hold the queries, keys and values, one row for each token, and dₖ is how many numbers a key has: 4 in the picture, 128 in Leafline's model.

- **The output**: kills takes 0.63 of frost's value, 0.14 of its own and 0.23 of basil's: (1.23, 0.23).
- **Why √dₖ**: if the numbers of a query q and a key k are independent, each with mean 0 and variance 1, q · k has variance dₖ: a spread (standard deviation) of 11.3 at 128.
- **Without it**: at 128, the largest of 8 weights is 0.91 on average. Softmax's slope is then near 0, and training hardly moves Q and K.
- **With it**: the spread is 1 at any dₖ, and the largest of the 8 weights 0.36 on average at 128.

> **More detail.**
>
> - The standard deviation is the square root of the variance. The assumption is roughly true at the start of training, when the weights are random.
> - The slope: when one weight is near 1, a small change of the scores barely changes the weights, so the [gradients](wiki:backpropagation) for Q and K are near 0.

## The mask

![Full attention over 6 tokens; the mask hides the tokens after each one, and softmax shares each row again: basil's weight on itself goes from 0.44 to 0.58](visuals/attn-mask.json)

A model that [writes one token after another](wiki:generating-text) can't look at tokens it hasn't written yet. The **causal mask** hides, for each token, every token after it, and softmax shares the weight among those left.

- **Causal**: each token sees itself and the tokens before it. GPT-2 and Leafline's model work this way.
- **Full**: every token sees all of them, as in BERT, which reads a whole text and writes none.
- **In training**: one pass over a text predicts the next token at every place at once, as no token sees the one it must predict.
- **In practice**: the hidden scores are set to −∞ before softmax, which gives the same weights.

> **More detail.**
>
> - The first token sees only itself, so its weight is 1. The last sees every token, so the mask leaves its row as it was.
> - Masks also hide padding, the filler tokens that make the texts of one batch the same length.

## Several heads

![Three made-up heads over the same 6 tokens with the mask: one looks at the token before, one at frost and basil, one at all tokens alike](visuals/attn-heads.json)

One head gives each token one weighted average. Several heads, each with its own query, key and value matrices, look for different things side by side, and their outputs are joined into one vector.

- **16 heads of 128** in Leafline's model: 16 × 128 = 2,048, the length of a token's vector.
- **About the same work** as one head of 2,048, as each head is that much smaller.
- **In BERT**, some heads look at the token before or after, some at the whole sentence, some at the object of a verb.
- **Made up**: the three heads drawn each follow a simple rule.

> **More detail.**
>
> - The heads of BERT were measured in "What Does BERT Look At? An Analysis of BERT's Attention" (2019). Some heads also link a pronoun to what it stands for.
> - The joined vector is multiplied by one more learned matrix, which mixes what the heads found.

## Longer texts

![Curves against the number of tokens: the attention weights grow 4 times from 1,000 to 2,000 tokens, the keys and values twice, and the parameters stay flat](visuals/attn-cost.json)

Each head has a weight for every pair of tokens, so twice as many tokens make four times as many. These weights are worked out for each text, not learned. The keys and values only double, and the matrices the model learned stay the same size.

- **1,000 tokens**, a question with its notes: 16 million weights in one layer of Leafline's model.
- **2,000 tokens**: 64 million weights, 4 times as many.
- **Keys and values**: 4.1 million numbers, then 8.2 million: twice. They are what the [cache](wiki:llm-inference#how-big-the-cache-gets) keeps.
- **Parameters**: 16.8 million in a layer's attention, at any length.

> **More detail.**
>
> - The causal mask sets nearly half of the weights to 0, at any length, so they still grow 4 times.
> - Fast kernels such as FlashAttention work through the weights block by block and never keep them all at once. The work still grows 4 times.
> - The rest of a layer works on each token alone, so it grows twice.

## Order

![Without positions, kills gets the same output in frost kills basil and basil kills frost; with rotary positions, a query and a key two places apart score 0.62 wherever they are](visuals/attn-positions.json)

Attention compares tokens by their vectors, not their places, so without a mask it can't tell frost kills basil from basil kills frost. Models add each token's place: to its vector, or by turning its query and key.

- **No positions**: with full attention, kills gets (1.23, 0.23) in both orders.
- **Absolute**: a vector for each place, often learned, is added to the token's vector. GPT-2 has 1,024, and none for place 1,025.
- **Rotary (RoPE)**: each pair of numbers of a query and a key is turned by an angle that grows with the place, faster for some pairs than for others.
- **Only the distance counts**: the made-up q at 3 and k at 1 score 0.62, and so do q at 6 and k at 4.

> **More detail.**
>
> - The mask tells a token which tokens came before it, but without positions not how far back each one is.
> - The first transformer added fixed waves, sines and cosines of many lengths, instead of learned vectors. LLaMA uses rotary positions, from the paper "RoFormer: Enhanced Transformer with Rotary Position Embedding".
