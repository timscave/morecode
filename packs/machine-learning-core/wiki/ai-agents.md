+++
title = "Tools and agents"
topics = ["LLM applications"]
order = 5
+++

![The program sends the model its text, the model writes a request for check_part with TW-30418, the program checks it and runs the tool on the parts system, and the result goes back into the text that the model reads next](visuals/agent-turn.json)

An **agent** is a language model that is given tools and runs in a loop until it can answer. A model on its own only writes text. To act, it writes text that asks for a tool, and the program around it does the rest.

- **The model**: writes the request, such as `check_part` with `TW-30418`. It runs nothing and reaches no system.
- **The program**: reads that text, checks it, runs the tool, and adds the result to the text.
- **The loop**: the model reads the longer text and writes again, until it writes an answer and not a request.

> **More detail.**
>
> - The pictures use [Tidewell](wiki:llm-applications#the-heat-pump-company-in-these-lessons)'s assistant. What the model writes in them is made up for the lesson: a real model words its requests in its own way.
> - Providers call a request a tool call or a function call, and one reply may hold several. The parts are the same.
> - [Search as a tool](wiki:retrieval-augmented-generation#search-as-a-tool) is the simplest agent.

## A workflow or an agent

![A workflow, Monday's digest, has the same next step every time; an agent, E-417 on a job, picks each next step from the last result](visuals/agent-flow.json)

A **workflow** is code that fixes the steps and where the model is used: list the new bulletins, summarise each, post the digest. In an **agent**, the model picks the next step from what it has read.

- **A workflow**, when the steps are known beforehand. It usually costs less, takes the same path each time, and each step can be tested alone.
- **An agent**, when the next step depends on the last result. For E-417 the bulletin names a part, and only then is there a part to check.
- **The simpler first**: one model call, then a workflow, and an agent when the steps can't be written down beforehand.
- **They mix**: a workflow may have a step where an agent works, and an agent may call a workflow as one of its tools.

> **More detail.**
>
> - “Workflow” and “agent” mean different things to different companies. Here a workflow is fixed by code, and an agent by the model.

## The loop

![One question as a loop: five turns, each reading the whole text so far, from 2,000 tokens to 4,000, and 15,000 tokens read in all](visuals/agent-loop.json)

Each turn, the program sends the model the whole text so far. The model asks for a tool or writes the answer. The loop ends on an answer, or when a limit is reached.

- **Look**: the model reads all of the text: the instructions, the tools' descriptions, the question, and every earlier call and result.
- **Act**: the program runs the call that the model asked for.
- **Look again**: the result is added, and the model reads the longer text.
- **Stop**: the reply is an answer, not a request.
- **What it remembers**: only this text. After the run it knows nothing, unless the program stores a note and puts it into the next run's text.

> **More detail.**
>
> - The sizes are assumptions: 2,000 tokens to start (instructions, tools, question), and 500 added by each call and its result.
> - With several agents, a lead gives each helper part of the task. A helper has a text of its own and hands back a short result, so the lead's text stays shorter. Together they usually read more than one agent would, so try one first.

## What a long run costs

![Tokens read in 5, 10 and 20 turns, 15,000, 42,500 and 135,000, and the cost of 10 turns with the earlier text cached, 10,100 against 42,500](visuals/agent-cost.json)

The model reads the whole text again each turn, so the tokens read grow faster than the turns do. Turn t, the t-th turn, reads 2,000 + 500 × (t − 1) tokens: 2,000 to start and 500 added by each earlier turn (both assumed).

- **Read in total**: 10 turns read 42,500 tokens, though the text at the last turn is 6,500.
- **Where it grows**: from 10 turns to 20, 3.2 times as many tokens are read.
- **A cache**: a provider can keep its work on [text it has read before](wiki:prompts-and-context#the-cached-start) and charge less to read it again. With every earlier token at a tenth of the price (assumed), those 10 turns cost as much as 10,100 fresh tokens, not 42,500.
- **Not free**: a cache lasts a limited time, which differs by provider. A run that waits for a person's yes may have to read the text again at full price.

> **More detail.**
>
> - In turn 10 the model reads 6,500 tokens, of which 500 are new. Changing something early in the text, such as a tool's description, makes all the text after it new.
> - If every one of Tidewell's 6,000 questions a day ran 5 turns, that is 90 million tokens read a day, or 30.6 million at the cached price. Only some questions would run as agents.
> - Some providers charge more than the normal price to write a cache entry, such as 1.25 times it. The sum leaves that out, and the tokens the model writes, which are priced apart.

## Ten steps

![Chance that every step is right: 95% for one step, 60% for ten, 89% for ten with a check and one retry, and 95% for ten steps that are each right 99.5% of the time](visuals/agent-steps.json)

A task of ten steps in a row is right only when all ten are. If each step is right 95% of the time, the chance that all ten are right is 0.95 × 0.95 × … ten times: 60%.

- **What that needs**: steps that are independent, one being right saying nothing about another, and no wrong step ever put right. Real steps are neither, so 60% is a first estimate.
- **A check and one retry**: assume the check catches 8 wrong results in 10 and flags no right one, and the retry is right 95% of the time, whatever went wrong the first time.
- **What that gives**: a step ends right 98.8% of the time, and ten steps 89%.
- **What it costs**: a check is another call, so about 20 calls instead of 10.
- **The other way round**: for ten steps to be right 95% of the time, each must be right 99.5% of the time.

> **More detail.**
>
> - The rates are assumptions, not measurements. A check that is itself a model also errs: it passes some wrong results and may flag right ones.
> - To know a real agent's rate, run it on questions with known answers, as in [the lesson on evaluating LLM systems](wiki:llm-evaluation).

## Tools and MCP

![A tool's description with name, description and inputSchema, a call with its arguments and its result with isError false, and an error that says what to try](visuals/agent-tool.json)

The model knows a tool only by its **description**: a name, what it does, and the inputs it takes. It writes a **call** with those inputs and gets a **result**. The description is text in the prompt, so write it with care. The picture is simplified.

- **One job**: `check_part` only reads and `order_part` only orders. A read can run freely, and an order can wait for a yes.
- **Clear names and inputs**: `part`, with an example such as TW-30418, tells the model what to write.
- **Errors that say what to do**: “No such part. Try a number like TW-30418.” lets the model try again. “Error 500” gives it nothing.
- **MCP**, the Model Context Protocol, is a protocol between an app and servers that offer tools and data. The app asks a server for its tools and calls them in one fixed format, so a server written once works with many apps.
- **Not a safety check**: its specification treats tool descriptions as untrusted unless the server is trusted, and says MCP can't enforce security itself.

> **More detail.**
>
> - The fields are those of the MCP specification, version 2026-07-28, the latest when this was written. `tools/list` returns each tool's `name`, `description` and `inputSchema`; `tools/call` takes a `name` and `arguments` and returns `content` and `isError`.
> - The specification also says that servers must validate inputs and check access, and that a person should be able to deny a tool call.

## Limits

![Caps of 12 turns, 40,000 tokens read and 60 seconds, a stuck run stopped after 9 turns at 36,000 tokens, and what the user is told when a cap is reached](visuals/agent-limits.json)

A loop can run until the bill arrives. The program, not the model, counts the turns, the tokens and the time, and ends the run.

- **Turns**: at most 12 for one question (assumed).
- **Money**: a provider charges for tokens, so a cap on tokens read, 40,000 here, bounds the cost roughly: the tokens the model writes are priced apart.
- **Time**: at most 60 seconds. The program checks the clock before each turn, and each call has a time-out.
- **Which comes first**: a run that repeats one failing search, adding as many tokens a turn as before, has read 36,000 tokens after 9 turns. A 10th would pass the cap, so the cap on tokens stops it before the cap on turns.
- **What the user gets**: what was done, what was not, and what to do next. Not silence, and not a half-done action.

> **More detail.**
>
> - The OWASP list for LLM applications, in its 2026 edition, names this risk: LLM06:2026, Unbounded Consumption.

## Before what can't be undone

![An order for TW-30418 times out; without a key the retry orders twice, with the key it is recognised; the fan motor, over €250, waits for a manager who sees the action and says yes](visuals/agent-yes.json)

Two things go wrong with an action that can't be taken back: a call can run twice, and a call can be wrong.

- **Twice**: an order times out and is sent again. The program makes a **key** for each order, before the first send, and sends it again on each retry. The tool answers a repeated key with the first answer and orders nothing more; the same key on a different order is refused. This is an [idempotency key](wiki:api-design#methods-and-idempotency).
- **A person's yes**: orders over €250, and every booking of leave, wait for a manager. The manager is shown what will happen: what, how much, for which job. The tool takes it from its own data, not from the model's words.
- **Few yeses**: if every call asks, people approve without reading. A run of 5 turns makes 4 tool calls. Ask for what can't be undone.

> **More detail.**
>
> - The MCP specification says there should be a person able to deny tool calls, and that a client should show a tool's inputs before it calls it.
> - A person's yes is also a check on a call that was written under another text's orders. The next lesson, [Prompt injection and guardrails](wiki:prompt-injection-and-guardrails), is about that.
