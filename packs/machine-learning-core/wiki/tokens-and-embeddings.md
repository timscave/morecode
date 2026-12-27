+++
title = "Tokens and embeddings"
topics = ["Language models"]
order = 1
+++

![A gardener's question, “Why are my courgettes wilting?”, cut into 8 tokens, each with its id and its row of the embedding table](visuals/token-ids.json)

A **tokenizer** cuts text into **tokens**, each an id in a fixed vocabulary, and a language model looks up each id's **embedding**, a vector it learned. Every question to [Leafline](wiki:language-models#the-gardening-app-in-these-lessons), our example app, goes this way.

- **Token**: a piece of text that is in the vocabulary: a word, part of a word, a sign, or a single byte.
- **Id**: the token's number. The small tokenizer of these pictures has 500; Leafline's has 32,000.
- **Embedding**: the row of the table for that id, a vector of numbers: 2,048 in Leafline's model.

> **More detail.**
>
> - The tokenizer of the pictures is trained in their source on 40 of Leafline's questions, which is why its vocabulary is small. The question drawn is not one of the 40.
> - GPT-2's tokenizer has 50,257 tokens: 256 bytes, 50,000 merges and one end-of-text token, as the Hugging Face documentation gives it (checked December 2026).
> - The embedding table is trained with the rest of the model. Looking up row 447 is the same as multiplying the table by a row of zeros with a 1 at place 447, a [one-hot](wiki:features#categories) row.

## Byte pair encoding

![Five words and how often each appears: o·w is joined first, then i·n on a tie with n·g, then ing, sow and sowing; growing, never seen, becomes g·r·ow·ing](visuals/token-bpe.json)

**Byte pair encoding** (BPE) builds the vocabulary from training text. It starts from single bytes, joins the pair of neighbouring tokens seen most often into one new token, and does it again until the vocabulary has the size asked for.

- **Counted inside words**: the text is split into words first, a space kept with the word after it, and each pair counts once for every time its word appears.
- **Ties**: a fixed rule settles them, so the same text always gives the same merges. This one takes the pair first in the alphabet; libraries have rules of their own.
- **New text**: cut into bytes, then the merges are replayed in the order they were learned.
- **Size**: 256 bytes, one token for each merge, and a few special tokens such as end-of-text.

> **More detail.**
>
> - Starting from bytes, as GPT-2 does, means no text is unknown: a letter such as é is 2 bytes, joined into one token if it is common enough.
> - Other tokenizers choose their merges otherwise. **WordPiece**, used by BERT, joins the pair that makes the training text most likely, and **Unigram** starts from many tokens and drops some.

## What tokens hide

![seedlings reaches the model as the single id 322, and the same question is 7 tokens in English and 25 in German for a tokenizer trained on English](visuals/token-limits.json)

The model gets ids, not letters, so it knows how a token is spelled only as far as training taught it. A tokenizer trained mostly on one language cuts other languages into more, shorter pieces, which cost more.

- **Letters**: ␣seedlings, with the space before it, is one id, 322. How many e's it has is a question about letters the model doesn't see.
- **Languages**: the same question of 6 words is 7 tokens in English and 25 in German, with this tokenizer trained on English.
- **The cost**: more tokens take more time and money, and leave less room in the text a model can read at once.
- **Real tokenizers**: the same text translated can be up to 15 times as many tokens in one language as in another.

> **More detail.**
>
> - The 15 times is from the paper "Language Model Tokenizers Introduce Unfairness Between Languages" (2023). It found large gaps even for tokenizers trained on many languages.
> - For Leafline, 1 question in 5 is in German. How much more those cost depends on how much German its tokenizer was trained on.

## Words as points

![Nine of Leafline's words as made-up points: fruiting crops, herbs and weather words each sit together](visuals/token-points.json)

An embedding is a point in a space of many dimensions. Training tends to put tokens that are used in the same way near each other, so a distance says something about meaning.

- **Near**: tomato, pepper and courgette are grown, watered and picked alike, and sit together.
- **Far**: frost is far from basil. They come up in other sentences.
- **Made up**: these points have 2 numbers each. Leafline's have 2,048, which no picture can show.
- **Used alike, not the same**: words of opposite meaning can be near, as they come up in the same sentences.

> **More detail.**
>
> - The table holds tokens, not words: courgett and es have a row each.
> - Pictures of real embeddings squeeze many numbers into 2 with a method such as [PCA](wiki:dimensionality-reduction), a lesson of Classical models, and lose most distances on the way.

## Learning from neighbours

![Six words start at random points and move as they are trained on their neighbours: after 300 passes the crops and the herbs are two groups](visuals/token-neighbours.json)

Vectors are learned from text: a word should predict the words near it. Each step pulls a word's vector towards its neighbours and pushes it away from a few words picked at random, so words with the same neighbours end up together.

- **Neighbours**: here the words up to two places away: ripe and fruit for tomato, fresh and leaves for basil.
- **Random words**: pushed away, or every vector would end up in one place. This is **negative sampling**.
- **No labels**: nobody said that tomato and pepper are alike. The text alone did.
- **In a language model**: the table is trained with the rest of the model, to predict the next token from those before it.

> **More detail.**
>
> - The picture runs **word2vec**'s skip-gram on 24 short sentences of 42 different words, with 2 numbers for each word. From 7 other random starts, the two groups came apart too.
> - Each word has two vectors here, one as itself and one as a neighbour. The picture draws the first.

## Comparing two vectors

![tomato and pepper have a dot product of 24 and a cosine of 0.96; a pepper twice as long doubles the dot product, not the cosine; tomato and basil have 0](visuals/token-cosine.json)

Two vectors are compared by multiplying them number by number and adding up: the **dot product**. Divided by their two lengths, it becomes the **cosine similarity**, which says only how close their directions are.

$$
\cos(u, v) = \frac{u \cdot v}{‖u‖ \; ‖v‖}
$$

Here u and v are two vectors, u · v is their dot product (24 for tomato and pepper), and under the line are their two lengths (5 each).

- **Cosine**: 1 for the same direction, 0 at a right angle, −1 for opposite ones. tomato and pepper: 0.96.
- **Dot product**: grows with the lengths. With a pepper twice as long it is 48, and the cosine is still 0.96.
- **Where each is used**: search by meaning often uses the cosine. [Attention](wiki:attention), the next lesson, uses the dot product.

> **More detail.**
>
> - A length is the square root of the sum of the squares: √(4² + 3²) = 5 for tomato. For vectors of length 1, the dot product is the cosine.
> - Finding the nearest of millions of vectors fast is [vector search](wiki:vector-search), a lesson of LLM applications.

## One word, two meanings

![leaves has one row in the table, and two different made-up vectors in “My tomato leaves are yellow” and “Who waters my basil when my neighbour leaves?”](visuals/token-context.json)

The table gives a token one vector, whatever the sentence. The model's layers then mix in the tokens around it, so the same token comes out of them with another vector in each sentence: a **contextual** vector.

- **In the table**: leaves has one row, the same in both questions.
- **After the layers**: leaves ① moves towards stem and petal, leaves ② towards goes and away. The numbers are made up.
- **What mixes them** is attention, the [next lesson](wiki:attention).

> **More detail.**
>
> - Vectors trained as word2vec's are of the first kind: one for each word, so the two meanings of leaves share one point.
> - Search by meaning uses one vector for a whole text, made from its tokens' contextual vectors.
