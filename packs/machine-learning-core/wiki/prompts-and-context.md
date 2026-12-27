+++
title = "Prompts and context"
topics = ["LLM applications"]
order = 1
+++

![Tidewell's fourth question of a chat as the model gets it: instructions, tools, 5 chunks, 3 earlier turns and the question, 4,440 tokens of an assumed window of 8,000, with 3,560 left for the answer](visuals/prompt-parts.json)

A language model never gets just "a question". The application builds one text from parts, in an order, and sends all of it again with every request. That text is the **prompt**, and what is in it is the **context**.

- **Instructions**: how to answer: from the chunks only, naming the chunk, and “not known” when they don't say.
- **Tools**: the names and descriptions of what the model [may call](wiki:ai-agents).
- **Chunks**: pieces of the company's texts that the [search](wiki:retrieval-augmented-generation) found for this question, 5 of 400 tokens each.
- **History and question**: the earlier turns of the chat, then the new question.
- **The window**: how many tokens one request can hold, the answer included. Here an assumed 8,000.

> **More detail.**
>
> - A provider's API marks the parts with roles (system or developer, user, assistant). The model still reads one sequence of [tokens](wiki:tokens-and-embeddings), and the provider's pages say which role outranks which.
> - The sizes are assumed: instructions of 500 tokens, tools of 1,000, a turn of the chat of 300. Real windows are larger, but every token in one is paid for on every request.

## What a change to the prompt does

![A vague prompt for E-417, then the same with a clear task, a role, an example and a format; the replies are made up](visuals/prompt-changes.json)

The prompt is the part the application writes, so changing it changes the replies. Whether a change helps depends on the model and on the questions, so it is tested, not assumed.

- **Say what is wanted**: the task, from which texts, in what form. Anthropic's guide starts there, and OpenAI's sets out identity, instructions, examples and context.
- **Examples**: a few that differ from each other, 3 to 5 in Anthropic's guide. The GPT-3 paper (2020) found that examples in the prompt raised scores on many tasks.
- **A role**: a line that sets voice and focus. A study of 162 roles on 2,410 factual questions found that adding one did not raise accuracy.
- **A format**: the fields the app reads. Asked for in the prompt it is a request, not a promise; a provider's structured-output setting is meant to make the reply fit a schema.
- **Then measure**: each version on Tidewell's 120 questions, as [Evaluating LLM systems](wiki:llm-evaluation) shows.

> **More detail.**
>
> - “Let's think step by step” was measured in 2022 on one model, text-davinci-002: MultiArith went from 17.7% to 78.7% and GSM8K from 10.4% to 40.7%. Those are arithmetic questions; for Tidewell's lookups the 120 questions say.
> - Anthropic's guide says to treat a technique that names a model as measured on that model, and to test it on your own evaluations (checked December 2026).

## When the history fills the window

![The chat grows 300 tokens a turn: at question 13, 860 of 8,000 tokens are left; cut, summarise and look up again leave 2,660, 2,360 and 3,260](visuals/prompt-history.json)

A chat is sent again from its start with every question, so it grows by about 300 tokens a turn. When the window is full, something goes, and each way gives up something else.

- **Full**: at question 13, 860 tokens are left, and an answer may need 1,000.
- **Cut**: drop the oldest turns. It costs nothing, and the job number given in turn 2 is gone.
- **Summarise**: the model writes a short version of the old turns. It costs a call, and a detail may not survive it.
- **Look up again**: keep all turns outside the prompt, [search](wiki:vector-search) them as documents, and bring back those that match. The search can miss.

> **More detail.**
>
> - A turn is a question of 40 tokens and an answer of 260. The summary of 300 tokens is assumed.
> - Cutting or summarising changes the history, which comes after the chunks, so the cached start below is not touched.

## A fact in the middle of a long text

![Two assumed curves of answers right against the place of the chunk with the answer among 10: one dips in the middle, one is flat](visuals/prompt-middle.json)

A model may not use every part of a long prompt equally well. One paper moved the passage with the answer through 10, 20 and 30 documents and measured. The curves here are assumed, in that shape.

- **In the paper** ("Lost in the Middle", 2023), four models of its time were often best with the answer first or last, and worst in the middle.
- **It depends on the model**: on a plainer lookup, one of them found the answer nearly every time, wherever it was.
- **Tidewell can measure it**: move the chunk with the answer to the first, middle and last place, for the questions that come with it, and compare.
- **Less is easier**: fewer chunks, the best first, as a [reranker](wiki:retrieval-augmented-generation#reranking) gives.

> **More detail.**
>
> - The models were MPT-30B-Instruct, LongChat-13B, GPT-3.5-Turbo and Claude-1.3. In the worst case GPT-3.5-Turbo scored below its rate with no documents at all, 56.1%.
> - Anthropic's guide says to put long documents first and the question last, for up to 30% better quality in tests it doesn't describe (checked December 2026). The 2023 paper found that moving the question changed multi-document answers little.

## The cached start

![Tidewell's prompt costs 3,540 input tokens; a request that reads its cached 1,500-token start costs 2,190, 62%, and one with a time stamp in the first line writes it again, 3,915](visuals/prompt-cache.json)

Every Tidewell prompt starts with the same instructions and tools. A provider can keep what the model worked out for that start, as [Making LLMs fast](wiki:llm-inference) shows, and charge a fraction to read it.

- **The price**, on both providers' pages (checked December 2026): a read costs 0.1 of an input token on many models and 0.05 or 0.025 on some newer ones; a write 1.25 at Anthropic and on OpenAI's newer models.
- **What must be the same**: every token up to the end of the start. A time stamp in the first line writes it again with every request; a date does it once a day.
- **So the order**: what stays comes first, and what changes, the chunks and the question, comes last.
- **How long**: without use it lapses, after 5 minutes at Anthropic by default and at least 30 at OpenAI for its newer models.
- **What to mark**: only the start, to pay 2,190. Anthropic's automatic mode, and OpenAI's implicit mode, also write the chunks and the question at 1.25. Each has a way to mark the start alone.

> **More detail.**
>
> - A read costs 150 where an uncached start costs 1,500. Written once and read once is 1.35 times the start, against 2 for two uncached requests. The answer is the same with or without a cache.
> - Longer lives cost more to write: 1 hour at 2 times at Anthropic, 12 hours at 2.5 at OpenAI. Some models read at 0.05, or 0.025.
> - A start under a minimum length is sent but not cached: 1,024 tokens at OpenAI, 512 to 4,096 at Anthropic by model. Tidewell's 1,500 is not enough on the 2,048 and 4,096 ones.

## Prompts as code

![A prompt file with its tools, model version, 120 test questions and last run in the repository, and the steps of a change: one change, a run, a comparison, a look at the changed answers, keep or drop](visuals/prompt-code.json)

A prompt is easy to change and hard to judge. Keep it as a file in the repository, and treat each change as a change of code, with a test.

- **One change at a time**: with two together, a better score can't be put down to either.
- **A test that runs**: the 120 questions, scored, and compared with the last run.
- **The model belongs to it**: OpenAI's guide advises pinning to a model snapshot, as another one of a family may answer differently.
- **The changed answers**: read them. A score alone hides which ones moved.

> **More detail.**
>
> - The questions, the tools and the model's version sit beside the prompt, so that a run can be repeated.
> - Text in the chunks can give the model orders of its own: [prompt injection](wiki:prompt-injection-and-guardrails). [A support assistant](wiki:design-support-assistant) puts this topic's lessons together.
> - The same guide advises tests and evaluation suites that measure prompt behaviour (checked December 2026).
