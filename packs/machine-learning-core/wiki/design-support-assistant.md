+++
title = "Design a support assistant"
topics = ["Case studies"]
order = 7
+++

![Hana writes that a kettle came dented; the program reads Hana's orders and the help page on damage, the model asks for a refund, the shop's rules say yes, and the answer cites Returns §2](visuals/support-chat.json)

**Kettlebay** is a made-up online shop for pans, knives and kettles. It wants a chat assistant that answers from its help pages, looks up orders and gives small refunds. Its numbers are assumptions, and every chat in the pictures is made up.

## Problem framing

![What to ask about Kettlebay's chats, and three things to leave out](visuals/support-scope.json)

Ask where the questions come from and what a person costs: the assistant is worth the people's time it saves, less its mistakes.

- **The question**: 8,000 chats a day; 6 in 10 about an order, 3 in 10 answered by the help pages.
- **What it does**: answers with its source, hands over to a person, or asks for a refund.
- **Out of scope**: email, phone and selling; ask if they're in.

> **More detail.**
>
> - A person costs €4 a chat (assumed: about 8 minutes at €30 an hour).
> - Its parts are those of [LLM applications](wiki:llm-applications): [retrieval](wiki:retrieval-augmented-generation), [tools](wiki:ai-agents) and [guardrails](wiki:prompt-injection-and-guardrails). This page puts them together.

## Metrics

![Assumed: the model's tokens cost 8.58 cents a chat, a hand-over €4 more, a wrong answer €10 more, a refund not due its amount](visuals/support-costs.json)

A hand-over is not a failure: for a question the help pages don't answer, it is the right outcome. A wrong answer that is believed is.

- **Before it ships**: 300 test chats written from past ones by the support leads, each with its right outcome: an answer and its source, or a hand-over.
- **Once used**: a sample people read, chats solved, hand-overs, refunds and cost a day ([below](#measuring-answers-nobody-labelled)).

## Data and features

![Assumed: turn 1 reads 3,650 tokens: instructions 1,500, tools 500, the customer's orders 400, 4 help chunks 1,200, the message 50](visuals/support-context.json)

Nothing is trained. The model sees the [prompt](wiki:prompts-and-context) the program builds each turn, a turn being a message and its answer.

- **The start**: instructions and tools, the same in every chat.
- **The orders**: read by the program for the signed-in customer, never by a number the model writes, as [a tool checks the user](wiki:prompt-injection-and-guardrails#the-tool-checks-the-users-rights).
- **Help chunks**: 4, [searched](wiki:vector-search) in 400 help pages, indexed again [when one changes](wiki:retrieval-augmented-generation#keeping-the-index-fresh).

> **More detail.**
>
> - Two years of past chats with people give the most asked questions and the 300 test chats.

## Model

![Assumed: of 300 test chats, 192 answered right, 12 plus 6 wrong, 74 handed over as they should be and 16 not needed: €566](visuals/support-model.json)

The simplest first: the search alone, showing three help pages. The 6 chats in 10 about an order still reach a person.

- **Then a large model** with the help chunks, the orders and two tools: one asks for a refund, one hands over.
- **Chosen on the 300**: a prompt or model version is kept if it beats the last, [question by question](wiki:llm-evaluation#does-the-new-prompt-help).
- **The decision**: an answer only with a source; no source, a hand-over.

> **More detail.**
>
> - Nothing is tuned: a prompt and retrieval come first, as in [prompt, retrieval or fine-tuning](wiki:fine-tuning#prompt-retrieval-or-fine-tuning).

## Serving and monitoring

![Assumed: one turn takes 0.3 seconds to read the orders and search, 0.9 for the first words, and 4.2 for the rest, streamed](visuals/support-serving.json)

A customer waits on each answer, so the first words must come fast; the rest is streamed.

- **Changed on purpose**: a new prompt or model version only after the 300 tests and an A/B test.
- **Watched daily**: hand-overs, solved chats, refunds paid against the usual, cost.

## Deep dives

### An answer with its source, or a hand-over

![Dario asks for a lid the help pages don't mention; after two turns without a source the program hands over to Selin with a summary](visuals/support-handover.json)

No source, no answer: a person takes over in the same chat.

- **When**: the customer asks, no source is found, the topic is on the shop's list (an injury, a lawyer, deleting an account), or two turns in a row fail.
- **What the person gets**: the turns, the order, the reason, and a summary, so the customer says nothing twice.
- **Always a way**: a button for a person in every turn; out of hours it takes a message.

### A refund the model asks for

![The model writes ask_refund; the program checks five rules on the order, refunds once with a key even when sent twice, and sends €80 to a team lead](visuals/support-refund.json)

The model only asks. The program decides, by rules in code that no wording changes.

- **The rules**: the customer's own order, delivered, within 30 days, not refunded yet, at most €50, and €100 a customer a month.
- **A key** for each refund, made before the first try, so a retry pays once: an [idempotency key](wiki:ai-agents#before-what-cant-be-undone).
- **Above a cap**: a team lead's yes.
- **A review that gives the model orders**: untrusted text stays, private data is the customer's own, so cut the [way out](wiki:prompt-injection-and-guardrails#three-things-together): links to Kettlebay only, a refund tool that takes an order and a reason code.

![Assumed: 9,000 refunds a month cost €252,000; 2 in 100 not due cost €5,040; 100 accounts at the caps at most €10,000](visuals/support-caps.json)

The caps bound a mistake. Checking every refund by hand would cost €36,000 a month.

> **More detail.**
>
> - A customer who isn't signed in gets the help pages only, and a link to sign in.
> - Stripe's API, for one, takes an `Idempotency-Key` with a request and answers a retry with the first result.

### Measuring answers nobody labelled

![Assumed: people judge 172 of 200 chats good, 80.5% to 90.1%; a grader, solved chats, thumbs and an A/B test each miss something](visuals/support-signals.json)

Nobody writes down the right answer of a real chat. Use several signals, each with a blind spot.

- **People read 200 a week**, drawn at random: an interval about 10 points wide, so a change under 5 points goes unseen.
- **A model grader** reads every chat, [checked against people](wiki:llm-evaluation#a-model-as-the-grader) on the 200.
- **Solved**: no second contact within 7 days. A customer who gave up looks solved: a silence is not a success.
- **Thumbs**: on 4 chats in 100. They say what went wrong, not how often.
- **An A/B test** of a new prompt, with [guardrails](wiki:offline-and-online-evaluation#three-kinds-of-measure): refunds a chat, second contacts, complaints.

### What a chat costs, and how to halve it

![Assumed: turn by turn a chat reads 3,650, 5,150, 6,650 and 8,150 tokens: 8.58 cents, €686.40 a day](visuals/support-turns.json)

Each turn reads the whole chat again, here with every earlier turn's chunks.

![Assumed: €686 a day, €516 with the cached start, €343 with a shorter history, €258 with no model for tracking; a small model too, €212](visuals/support-halve.json)

- **The cached start**: read at a tenth of the price, [only the start marked](wiki:prompts-and-context#the-cached-start). Same answers.
- **A shorter history**: earlier turns without their chunks. A detail found then is gone, unless searched again.
- **No model for tracking**: a button shows the parcel's status. A parcel marked delivered that isn't there goes on to the model.
- **They don't add up**: the first two cut different tokens; the third takes a quarter of what is left.
- **A small model** for simple chats saves €46 a day. On 120 test chats it broke 6 and fixed 2: if that is real, €400 a day of wrong answers.

> **More detail.**
>
> - p = 0.29 for 6 against 2: the test can't tell. Keep the large model until a bigger test can.
> - People cost far more: 1 chat in 100 solved instead of handed over saves €320 a day.

### The whole design

![The whole design: the assistant reads the help index and the customer's orders, asks the refund program, hands over through a queue, and logs every turn](visuals/support-design.json)

Answers from named sources, actions decided in code, and people a button away.

> **More detail.**
>
> - **What to say in order**: what a person costs, a hand-over as a right outcome, test chats, the orders from the session, refund rules and a key, caps worked out a month, signals for unlabelled chats, cost turn by turn.
> - **Expect a follow-up on a second language**: test chats in it, and help pages in it, or answers that say they come from the English page.
