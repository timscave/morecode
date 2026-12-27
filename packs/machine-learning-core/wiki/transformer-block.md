+++
title = "The transformer"
topics = ["Language models"]
order = 3
+++

![basil's vector of 4 numbers goes through a small block: it is normalised, attention gives an update that is added, then it is normalised again and the feed-forward layer's update is added](visuals/block-pass.json)

A transformer is one block repeated, 24 times in [Leafline](wiki:language-models#the-gardening-app-in-these-lessons)'s model. A block normalises each token's vector, adds what [attention](wiki:attention) takes from other tokens, normalises, and adds a feed-forward layer's update.

$$
m = x + \text{Attention}(\text{Norm}(x)) \qquad \text{out} = m + \text{FFN}(\text{Norm}(m))
$$

Here x is a token's vector coming in, d numbers long, m is x with attention's update added, out is what the block passes to the next one, and Norm divides a vector by the root of the mean of its squares.

- **Residual connection**: each of the block's two parts, attention and feed-forward, adds its update to the vector instead of replacing it, the [road around](wiki:training-deep-networks#a-road-around-the-layers) a layer.
- **Pre-norm**: the norm is on the input of each part. The sum is passed on as it is, until a last norm after the top block. GPT-2 and many models since.
- **Post-norm**: the 2017 paper normalised after each add, m = Norm(x + Attention(x)), which needs a [warm-up](wiki:optimizers#warm-up-then-a-cosine) of the learning rate (below).
- **The picture's block**: d = 4, one head, random weights not shown (seed 2). The sums are real, the block untrained.

> **More detail.**
>
> - Training follows the slope of the loss [back through the layers](wiki:backpropagation). Through the adds it reaches every layer directly, not only through all the layers above it.
> - "On Layer Normalization in the Transformer Architecture" (2020) found that post-norm needs a learning rate that starts small and rises (a warm-up), and pre-norm trains without one.
> - This norm is RMSNorm, with a learned gain for each number, 1 here. [Layer normalisation](wiki:training-deep-networks#normalising-a-layers-numbers), the 2017 kind, also subtracts the mean first and adds a learned shift.

## Between tokens, then each token

![Attention weights of frost, kills and basil, with the later tokens hidden by the mask, and the feed-forward layer, where each output reads only its own token](visuals/block-mix.json)

Attention is the one part of a block where tokens exchange anything: basil's update is a weighted mix of frost, kills and itself. The feed-forward layer then works on each token alone, with the same weights for every token.

- **Attention**: mixes across tokens, with weights worked out again for each text.
- **Feed-forward**: two matrices with an activation between them, 4 times as wide inside as the vector: 8,192 in Leafline's model.
- **Same for every token**: one small [neural network](wiki:neural-networks), run on each token's vector separately.
- **Why both**: attention's output is a weighted sum of values, and the activation lets the block compute new features from what was gathered.

> **More detail.**
>
> - The second grid nudges each token's input and marks with 1 each output that changes, 0 where none does. The first shows the weights themselves.
> - The activation is ReLU in the picture and in the 2017 paper. Leafline's model is assumed to use GELU, as the code OpenAI released for GPT-2 does: a smooth ReLU, with the same parameters.

## Encoders and decoders

![Which tokens each token sees: all 4 in an encoder, those up to it in a decoder, and every token of the German question in the decoder of an encoder-decoder](visuals/block-kinds.json)

The same block is used three ways. An **encoder** lets each token see the whole text, a **decoder** only the tokens up to it, so it can write, and an **encoder-decoder** reads one text with an encoder and writes another with a decoder.

- **Encoder**, as BERT: reads a whole question to sort it into frost, pests or watering, or to make a vector to [search by](wiki:vector-search). It writes no text.
- **Decoder**, as GPT-2 and Leafline's model: masked attention, the [causal mask](wiki:attention#the-mask), so each place predicts the next token.
- **Encoder-decoder**, as the 2017 model and T5: its decoder also has **cross-attention**, queries from its tokens, keys and values from the encoder's.
- **Which one**: Leafline writes answers, so a decoder. Large decoders can also sort and translate from a prompt; small encoders do sorting and search cheaply.

> **More detail.**
>
> - BERT is trained by hiding words of a text and predicting them, which is masked language modelling. That mask hides input words, not later places.
> - The decoder of an encoder-decoder has the causal mask on its own tokens, and none on the encoder's.
> - T5 is from the paper "Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer" (2019).

## Counting parameters

![Leafline's 1.27 billion parameters: the feed-forward layers hold 805.3 million, attention 402.7 million, the embedding table 65.5 million and the norms 0.1 million](visuals/block-count.json)

How many parameters a model has follows from its sizes. In each of Leafline's 24 layers, attention has 4 matrices of 2,048 × 2,048 and the feed-forward layer 2 of 2,048 × 8,192, with no biases. With the embedding table, that makes 1.27 billion.

- **Attention**: 4 × 2,048² = 16.8 million a layer, for W_Q, W_K, W_V and the output matrix W_O.
- **Feed-forward**: two big matrices in each layer, 33.6 million parameters: two thirds of the layer, 63% of the whole model.
- **Embedding table**: 32,000 × 2,048 = 65.5 million, used again to [score the next token](wiki:generating-text).
- **Memory**: at 2 bytes each, the 1.27 billion parameters take 2.55 GB before anything is computed.

> **More detail.**
>
> - The norms' gains, 2,048 numbers each, two in each layer and one at the end, make 100,352: the total is then 1,273,595,904.
> - Rotary positions have no parameters. A model with its own output table has 65.5 million more, and GPT-2's layers also have biases.
> - A SwiGLU layer has three matrices, so it is made narrower to keep about the same count: three of 2,048 × 5,504 make 33.8 million.

## Mixture of experts

![The router of one layer sends each of the 5 tokens of “Do slugs eat basil?” to 2 of 8 experts, with a share for each; the other 6 get 0](visuals/block-experts.json)

A **mixture-of-experts** layer replaces a feed-forward layer by several, the experts, and a router that sends each token to a few of them. The model stores many parameters, and each token uses only some of them.

- **Router**: a small matrix that scores the experts for each token, in each such layer. The 2 best get the token, shared by softmax.
- **Total**: Leafline's model with 8 experts in each layer would have 6.91 billion parameters.
- **Active**: a token uses 2.08 billion of them, 30%: attention, 2 experts in each layer, and the table.
- **Memory**: all 6.91 billion stay loaded, 13.8 GB at 16 bits, as the next token may need any expert.

> **More detail.**
>
> - "Mixtral of Experts" (2024) picks two of eight experts for each token in each layer: 47 billion parameters, 13 billion active.
> - Training adds a term to the loss that keeps the experts' loads even. Without it, a router can come to send most tokens to a few experts.
> - The router's weights here are random, so which expert is picked means nothing.

## Since 2017

![The transformer then and now: the norm on each branch's input, RMSNorm, SwiGLU, rotary positions, shared keys and values, decoders alone, and experts in some](visuals/block-since.json)

The block of 2017 is still there in today's language models, with changes from later papers.

- **The norm**: on each branch's input since GPT-2 (2019), and RMSNorm from "Root Mean Square Layer Normalization" (2019).
- **The feed-forward layer**: SwiGLU, a gated layer, from "GLU Variants Improve Transformer" (2020).
- **Positions**: rotary, from "RoFormer: Enhanced Transformer with Rotary Position Embedding" (2021), as in [Order](wiki:attention#order).
- **Keys and values**: shared by groups of heads, from "GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints" (2023), which generalises multi-query attention, one key and value head for all.

> **More detail.**
>
> - Decoders alone: "Improving Language Understanding by Generative Pre-Training" (2018), the first GPT, kept only the decoder.
> - Experts: "Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer" (2017), between recurrent layers; in transformers, Mixtral among others.
> - Sharing keys and values saves memory while a model writes: see [Making LLMs fast](wiki:llm-inference#how-big-the-cache-gets).
