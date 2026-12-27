+++
title = "Generating text"
topics = ["Language models"]
order = 4
+++

![The model gives each next token a share, the likeliest is picked and appended, and the longer text is read again, until the end token wins: “Cut off the black leaves.”](visuals/generate-loop.json)

A model writes by repeating one step: it gives each token of its vocabulary a share, its chance to come next, picks one, appends it, and reads the longer text again. [Leafline](wiki:language-models#the-gardening-app-in-these-lessons)'s answers of 200 tokens take 200 rounds.

- **Scores**: the last layer gives one score to each of the 32,000 tokens. Softmax turns them into shares that add up to 100%.
- **Pick**: here the likeliest every time, which is **greedy decoding**. The next sections draw one at random instead.
- **Append**: the token picked becomes part of the input of the next round.
- **Stop**: when the end token is picked, which training taught, or at a cap on the number of tokens that the app sets.

> **More detail.**
>
> - The answer and its shares are made up for the picture.
> - Working through the whole text again in every round is the work that the cache of [Making LLMs fast](wiki:llm-inference) saves.

## Temperature

![The same five scores after “Cover the basil with” at T = 1, 0.2 and 2: ␣fleece gets 57.5%, 99.3% and 38.4%, and at T = 0 all of it](visuals/generate-temperature.json)

The **temperature** T divides every score before softmax. Below 1 it pulls the shares apart, so the likeliest token wins more often. Above 1 it brings them together, so unlikely tokens come up more.

$$
p_i = \frac{e^{z_i / T}}{\sum_j e^{z_j / T}}
$$

Here pᵢ is the share of token i, zᵢ its score, T the temperature, and the sum under the line runs over every token j of the vocabulary.

- **T = 1**: the model's own shares. ␣fleece 57.5%, ␣cloth 21.2%.
- **T = 0.2**: ␣fleece 99.3%, so nearly the same text each time.
- **T = 2**: ␣snow, a poor choice, goes from 1.9% to 7.0%.
- **T = 0**: a division by 0. It is taken as the limit: the likeliest token gets everything, which is greedy decoding.

> **More detail.**
>
> - T never changes the order of the tokens: the likeliest stays the likeliest. The five tokens are treated here as if they were the only ones.
> - On a real server the same prompt can still give different answers. vLLM's documentation says it does not guarantee reproducible results by default: a server needs its batch invariance, and the same hardware and version (checked December 2026).

## Cutting the tail

![Six shares after “Water the basil in the”: top-k keeping 3 and top-p at 0.8 each keep ␣morning, ␣evening and ␣pot; top-k then top-p keeps 2](visuals/generate-cut.json)

Drawn from all 32,000 tokens, a pick comes now and then from the long tail of poor ones. **Top-k** keeps a fixed number of the likeliest, **top-p** the fewest likeliest whose shares together reach a set level. Either way, the tokens kept share 100% again.

- **Top-k, keeping 3**: ␣morning, ␣evening and ␣pot, which then share 100%: 65.2% for ␣morning.
- **Top-p at 0.8**: ␣morning and ␣evening reach only 79.5%, so ␣pot is kept too. It keeps 3 here, and more where shares are flat.
- **Both**: top-k first, then top-p on the shares left, leaves 2 tokens here. The other order leaves 3, and libraries differ.
- **Temperature first**: these shares are at T = 1. A lower T makes the shares steeper, so top-p keeps fewer tokens.

> **More detail.**
>
> - Top-p is also called nucleus sampling, from "The Curious Case of Neural Text Degeneration" (2019).
> - A fixed number fits only some shapes: where many tokens are good, 3 cuts some of them, and where one is, 3 keeps two poor ones. Top-p follows the shape.

## Likeliest or drawn

![Leafline's tasks: the pest's name, JSON for the app and a test run twice take the likeliest token; an answer is drawn at T 0.7, five names for a bed at T 1](visuals/generate-choice.json)

The likeliest token every time gives the same text for the same prompt, in principle, as a parser or a test wants. Servers can still differ a little, see [Temperature](#temperature). Drawing gives varied text, at the cost of a poorer token now and then.

- **One right answer**: the pest's name, JSON for the app, a test run twice: the likeliest.
- **Many good answers**: Leafline's answers to gardeners are drawn at T 0.7, so they don't all read alike.
- **Ideas**: 5 names for a flower bed at T 1. The likeliest names would come out nearly the same each time.
- **Starting points**: such temperatures are tried on a set of questions and [compared](wiki:llm-evaluation), not set by taste.

> **More detail.**
>
> - Long greedy texts often repeat themselves, a loop the likeliest tokens fall into. The paper on nucleus sampling measured it on texts its model wrote.

## The likeliest text

![Greedy takes Yes, 0.5, then the comma, 0.4: a text of share 0.20; Only, 0.3, then if, 0.9, gives 0.27](visuals/generate-greedy.json)

The share of a whole text is the product of the shares of its tokens. Greedy decoding picks the likeliest token at each step, which is not the likeliest text: a first token that looks worse can lead to a much likelier second.

- **Greedy**: Yes, then the comma: 0.5 × 0.4 = 0.20.
- **Likelier**: Only, then if: 0.3 × 0.9 = 0.27.
- **Beam search** keeps the b likeliest beginnings at each step. With b = 2 it keeps Yes and Only, and finds “Only if”.
- **Its use**: translation and short answers. Chat answers are mostly drawn.

> **More detail.**
>
> - The shares are made up.
> - The likeliest text of all can't be found by trying every text: 32,000²⁰⁰ of them for 200 tokens.

## Output that must be JSON

![The app needs JSON: “Sure” is ruled out and { gets 100%; for frost, true and false share 80% and 20%; after true only } is allowed](visuals/generate-json.json)

When an app reads the answer as data, **constrained decoding** gives no share to any token that would break the form, before the pick, and the rest share 100% again. The output then has the form, whatever the model would have written.

- **The form**: a JSON schema or a grammar, turned into the tokens allowed after what is written so far.
- **At the start**: only { can begin the object, so “Sure”, with 45%, is ruled out.
- **A choice**: frost is true or false, so these share 100% again, 80% and 20%, and “yes” is ruled out.
- **What it can't promise**: that frost is really true, or a closing }, if the answer reaches its token cap first.

> **More detail.**
>
> - A token ruled out has its score set to −∞ before softmax, as the causal mask does in attention.
> - A token can be several characters, so each one is checked against the grammar from where the text has got to.
> - Asking for JSON in the prompt is a request the model may not follow. The mask is a rule.

## Likely isn't true

![“Basil is killed by” gives ␣frost 88%; “Leafline Gold tomatoes ripen in”, a variety made up for this lesson, still gives a month: ␣July 31%](visuals/generate-made-up.json)

A share says how well a token continues the text, as learned from the training text, not whether the text is true. A question about something no text describes still gets fluent tokens, and once picked they read as sure as a fact.

- **Seen often**: “Basil is killed by” → ␣frost, 88%.
- **Never seen**: Leafline Gold, made up here, still gets a month: ␣July 31%, ␣August 28%.
- **What the gardener reads**: “They ripen in July.” The 31% is not in the text.
- **What helps**: the facts given in [the prompt](wiki:prompts-and-context), as [retrieval](wiki:retrieval-augmented-generation) does, an answer that may say “I don't know”, and checks.

> **More detail.**
>
> - [Pretraining](wiki:pretraining-and-scaling)'s loss compares a token only with the next token of the training text.
> - Shares spread over many tokens are a sign of trouble, not a proof: a share can be high and the claim wrong. Some APIs, OpenAI's for one, return them as log probabilities.
> - The shares are made up.
