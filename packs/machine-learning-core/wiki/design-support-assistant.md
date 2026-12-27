+++
title = "Design a support assistant"
topics = ["Case studies"]
order = 7
+++

![Hana writes that a kettle came dented; the program reads Hana's orders and the help page on damage, the model asks for a refund, the shop's rules say yes, and the answer cites Returns §2](visuals/support-chat.json)

**Kettlebay** is a made-up online shop for pans, knives and kettles. It wants a chat assistant that answers from its help pages, looks up orders and gives small refunds. Its numbers are assumptions, and every chat in the pictures is made up.

## Problem framing

![What to ask about Kettlebay's chats, and three things to leave out](visuals/support-scope.json)

Ask what a person costs: the assistant is worth the people's time it saves, less its mistakes.

- **Out of scope**: email, phone and selling; ask.

> **More detail.**
>
> - A person costs €4 a chat (assumed: about 8 minutes at €30 an hour).
> - Its parts are those of [LLM applications](wiki:llm-applications): [retrieval](wiki:retrieval-augmented-generation), [tools](wiki:ai-agents) and [guardrails](wiki:prompt-injection-and-guardrails). This page puts them together.

## Metrics

![Assumed: the model's tokens cost 8.58 cents a chat, a hand-over €4 more, a wrong answer €10 more, a refund not due its amount](visuals/support-costs.json)

A hand-over is not a failure: for a question the help pages don't answer, it is the right outcome. A wrong answer that is believed is one. So the assistant answers only when

$$
10(1 - p) < 4
$$

Here p, the chance that the answer is right, must be above 0.6. It is a second model's score that the source backs the answer, [calibrated](wiki:classification-metrics#calibration) on past chats. No source, no answer, whatever p is.

- **Before it ships**: 300 test chats from past ones, each with its right outcome: an answer and its source, or a hand-over.
- **Once used**: signals for chats nobody labelled ([below](#measuring-answers-nobody-labelled)).

## Data and features

![Assumed: turn 1 reads 3,650 tokens: instructions 1,500, tools 500, the customer's orders 400, 4 help chunks 1,200, the message 50](visuals/support-context.json)

Nothing is trained. The model sees the [prompt](wiki:prompts-and-context) the program builds each turn, a turn being a message and its answer.

- **The start**: instructions and tools, the same in every chat.
- **The orders**: the program reads them for the signed-in customer, as [a tool checks the user](wiki:prompt-injection-and-guardrails#the-tool-checks-the-users-rights).
- **Help chunks**: 4, [searched](wiki:vector-search) in 400 help pages, indexed again [when one changes](wiki:retrieval-augmented-generation#keeping-the-index-fresh).

> **More detail.**
>
> - Two years of past chats with people give the most asked questions and the 300 test chats.

## Model

![Assumed: of 300 test chats, 192 answered right, 12 plus 6 wrong, 74 handed over as they should be and 16 not needed: €566](visuals/support-model.json)

The simplest first: the search alone, showing help pages. The 6 chats in 10 about an order still reach a person: 4,800 a day, €19,200.

- **Then a large model** with the chunks, the orders and two tools: ask for a refund, hand over.
- **Chosen on the 300**: a version is kept if it beats the last, [question by question](wiki:llm-evaluation#does-the-new-prompt-help). Its €566 is [a best case](wiki:llm-evaluation#choosing-on-the-test-set): the chosen one is scored once on fresh chats.

> **More detail.**
>
> - Nothing is tuned: a prompt and retrieval come first, as in [prompt, retrieval or fine-tuning](wiki:fine-tuning#prompt-retrieval-or-fine-tuning).

## Serving and monitoring

![Assumed: one turn takes 0.3 seconds to read the orders and search, 0.9 for the first words, and 4.2 for the rest, streamed](visuals/support-serving.json)

A customer waits on each answer, so the first words must come fast; the rest is streamed.

## Deep dives

### An answer with its source, or a hand-over

![Dario asks for a lid the help pages don't mention; after two turns without a source the program hands over to Selin with a summary](visuals/support-handover.json)

A person takes over in the same chat.

- **When**: the customer asks, or the topic is on a list, such as an injury. With no source, or p under 0.6, the reply says so and offers a person; a second such turn in a row hands over.
- **What the person gets**: the turns, the order, the reason and a summary, so the customer says nothing twice.
- **Always a person**: a button in every turn; out of hours it takes a message.

### A refund the model asks for

![The model writes ask_refund; the program checks five rules on the order, refunds once with a key even when sent twice, and sends €80 to a team lead](visuals/support-refund.json)

The model only asks. The program decides, by rules in code that no wording changes.

- **The rules**: the customer's own order, delivered less than 30 days ago, not refunded yet, at most €60, and €100 a customer a month.
- **Refused by the rules**: nothing is paid, and the chat goes to a person.
- **A key** for each refund, made before the first try, so a retry pays once: an [idempotency key](wiki:ai-agents#before-what-cant-be-undone). Above a cap, a team lead's yes.
- **Orders hidden in a review or a courier's note**: someone else's text beside private orders. Cut the [way out](wiki:prompt-injection-and-guardrails#three-things-together): links to Kettlebay only, a refund tool that takes an order. A customer's own words only reach the rules.

![Assumed: 9,000 refunds a month cost €252,000; 2 in 100 not due cost €5,040; a check of each pays only under 67 seconds](visuals/support-caps.json)

The caps bound a mistake or a fraud, and don't stop it. Checking each refund by hand pays only if it takes under about a minute (€0.56).

> **More detail.**
>
> - A customer who isn't signed in gets the help pages only, and a link to sign in.
> - Stripe's API v1, for one, takes an `Idempotency-Key` and answers a retry with the first result for at least 24 hours; the same key with other parameters is an error.

### Measuring answers nobody labelled

![Assumed: people judge 172 of 200 chats good, 80.5% to 90.1%; a grader, solved chats, thumbs and an A/B test each miss something](visuals/support-signals.json)

Nobody labels a real chat. Use several signals, each with a blind spot.

- **People read 200 a week**, drawn at random: two weeks compared need a gap of about 7 points to rule out chance.
- **A model grader** reads every chat, once [checked against people](wiki:llm-evaluation#a-model-as-the-grader).
- **Solved**: no second contact in 7 days, which counts one who gave up.
- **An A/B test** of a new prompt, with [measures that must not get worse](wiki:offline-and-online-evaluation#three-kinds-of-measure): refunds a chat, second contacts, complaints.

### What a chat costs, and how to halve it

![Assumed: turn by turn a chat reads 3,650, 5,150, 6,650 and 8,150 tokens: 8.58 cents, €686.40 a day](visuals/support-turns.json)

Each turn reads the whole chat again, with every earlier turn's chunks. With the test's mix of chats, tokens are 4.5% of a day's €15,100; people and wrong answers are the rest.

![Assumed: €686 a day, €516 with the cached start, €343 with a shorter history, €258 with no model for tracking; a small model too, €212](visuals/support-halve.json)

- **The cached start**: read at a tenth of the price (assumed), [only the start marked](wiki:prompts-and-context#the-cached-start). Same answers.
- **A shorter history**: earlier turns without their chunks, whose details are then gone.
- **No model for tracking**: a button shows the parcel's status; a lost one goes on to the model.
- **A small model** for simple chats saves €46 a day, but may break more answers than it fixes: if real, €400 a day.

> **More detail.**
>
> - **Together** the three save 62%: the first two cut different tokens, so they add; the third takes a quarter of what is left.
> - Thumbs, on 4 chats in 100, say what went wrong, not how often.
> - On 120 test chats the small model broke 6 and fixed 2: p = 0.29, so the test can't tell. Keep the large model until a bigger test can.
> - Caching each turn's end too costs about €350 a day, as little as a shorter history, and loses nothing, if the next message comes within the cache's life.
> - 1 chat in 100 moved from a person to a right answer saves €320 a day; if the answer is wrong it costs €480 more.

### The whole design

![The whole design: the assistant reads the help index and the customer's orders, asks the refund program, hands over through a queue, and logs every turn](visuals/support-design.json)

Answers from named sources, actions decided in code, and people a button away.

> **More detail.**
>
> - **What to say in order**: what a person costs, a hand-over as a right outcome, the cut-off from the costs, test chats, the orders from the session, refund rules and a key, caps worked out a month, signals for unlabelled chats, cost turn by turn.
> - **Expect a follow-up on a second language**: test chats in it, and help pages in it, or answers that say they come from the English page.
