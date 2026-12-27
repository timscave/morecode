+++
title = "Retrieval-augmented generation"
topics = ["LLM applications"]
order = 3
+++

![An engineer asks how many days of annual leave carry over: the model alone makes up 10 days, while with the leave policy found first it answers 8 days and cites section 2](visuals/rag-leave.json)

**Retrieval-augmented generation** (RAG) searches a company's texts, puts what it finds in the prompt, and has the model answer from it, citing it. Asked alone about [Tidewell](wiki:llm-applications#the-heat-pump-company-in-these-lessons)'s leave, a model guesses.

- **Retrieval**: a [vector search](wiki:vector-search), often with a word search, finds the chunks nearest the question.
- **Augmented**: the chunks go into the prompt, beside the question.
- **Generation**: the model writes an answer from them, and names the chunk each part came from.
- **No training**: in this setup the model is not changed. A changed text changes the answers once it is indexed again.

> **More detail.**
>
> - The model's answers in these pictures are written for the lesson. A real model asked without the policy may give any number, or say it doesn't know.
> - A model knows only what was in its training text, up to the date it was collected. Tidewell's policy was never in it.
> - The name is from the paper "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks" (2020). It did train its generator and its question encoder on each task; the documents' encoder and index stayed fixed.

## Two pipelines

![Documents in, ahead of time: split, embedded and stored with source and readers. Questions out, at once: embedded by the same model, searched with the asker's groups, answered from 5 chunks](visuals/rag-pipelines.json)

RAG is two pipelines that meet at the index. One prepares the texts whenever they change; the other answers each question at once, and has to be fast.

- **Documents in**: cut into chunks, each chunk embedded, and stored with its text, its source, its version and who may read it.
- **Questions out**: the question embedded by the same model, searched, and 5 chunks put in the prompt.
- **The same embedding model** on both sides. A new model means embedding all 10 million chunks again, documents and job notes.
- **Permissions** are checked in the search, with the asker's groups, before any chunk reaches the prompt.

> **More detail.**
>
> - The prompt also says how to answer: only from the chunks, with their sources, and "I don't know" when they don't hold the answer. That is the lesson [Prompts and context](wiki:prompts-and-context).
> - A chunk keeps its document's id, so a changed or deleted document can find and replace all its chunks.

## Chunk size

![The leave policy cut three ways and searched with BM25: by sentence, Up to 3 days comes first, from the wrong section; by section, Annual leave comes first with the answer; whole, it is one chunk of 10 lines](visuals/rag-chunks.json)

A chunk is what the search can find and what the model reads. Too small, and it loses what it is about; too large, and the answer is a line among many that the model has to find.

- **Sentences**: “Up to 3 days carry over” comes first, 3.54 against 3.37. It is about time off in lieu, and the sentence no longer says so.
- **Sections with their heading**: Annual leave comes first, 3.26 against 1.59, and its 3 lines hold the answer, 8 days.
- **Whole**: every question about leave finds the policy, and gets all of it to read.
- **A common start**: a few hundred tokens, cut where the document has headings, each chunk with its heading.

> **More detail.**
>
> - The picture runs BM25 on the three cuttings of the same 74 words, a toy beside a real policy, whose sections come nearer a few hundred tokens. Words are only lower-cased, so "day" and "days" differ.
> - A vector of a long chunk is also a mix of many topics, near none of them.
> - Chunks may overlap by a sentence or two, so that a line cut in half is whole in one of them.
> - Models tend to use what is at the start and the end of a long prompt better than [what is in the middle](wiki:prompts-and-context#a-fact-in-the-middle-of-a-long-text): "Lost in the Middle: How Language Models Use Long Contexts" (2023).

## Reranking

![BM25 finds 50 chunks; a reranker reads the question with each and moves bulletin 44, about the Aurora 7, from 4th to 1st; the 5 first go into the prompt](visuals/rag-rerank.json)

The first search is fast because each chunk's vector was made before any question. A **reranker** reads the question and the chunk together, so it can tell an Aurora 7 from an Aurora 9: slower, so it reads only the 50 found.

- **First stage**: words, vectors or both find 50 chunks of millions, in milliseconds.
- **Reranker**: a model given the question and one chunk as one text. It returns a score, and runs once for each of the 50.
- **What it sees**: the words of both at once, so “Aurora 7 only” in a chunk can change how well it fits this question.
- **Kept**: the best 5 go into the prompt, so the model reads less and what it reads is better.

> **More detail.**
>
> - A model that embeds question and chunk apart is a **bi-encoder**; one that reads them together is a **cross-encoder**. The reranker's scores in the picture are made up, as no model runs here.
> - Its cost grows with the chunks it reads: 50 a question, at 6,000 questions a day, are 300,000 runs a day.

## Keeping the index fresh

![HR changes the leave policy on Monday; that night's job adds only new documents and skips it; on Tuesday the answer says 5 days from version 6; with an event on each change, it says 8 from version 7](visuals/rag-stale.json)

The model answers from what is in the index, not from what is in the documents now. A change has to reach the index, and an answer should say which version it read.

- **A job that adds only new documents** misses changes: the policy kept its id, so its old chunks stayed.
- **An event for each change**, a document store's notice of a change or [change data capture](wiki:change-data-capture) on a database, makes the job replace that document's chunks.
- **Deletes** go the same way: a document taken down takes its chunks with it.
- **Each chunk carries its version and date**, so an answer can say how recent it is.

> **More detail.**
>
> - About 30 of Tidewell's documents change a day. Embedding the chunks of 30 documents takes far less than embedding again all 400,000 chunks of documents; the 9.6 million job notes are only added.
> - How fresh a table is, and how to watch it: [monitoring and freshness](wiki:monitoring-and-freshness).
> - A permission that changes, such as a document closed to everyone but managers, has to reach the index just as fast.

## Why an answer is wrong

![Assumed: of 120 test questions, 18 got a wrong answer: 4 had no document with the answer, 9 had it not among the 5 chunks found, and 5 had it found and not used](visuals/rag-diagnose.json)

A wrong answer has one of three causes, and each is fixed in another place. Check in order: is the answer in a document, is it in the chunks found, and did the answer use them.

- **Not there**: no document holds it. Add the text, or have the assistant say it doesn't know, which is then the right reply.
- **Not found**: the right chunk is not among the 5. Fix the search: words, chunks, a reranker.
- **Not used**: it was in the prompt, and the answer ignored it, went beyond it, or followed another chunk that misled it. Fix the prompt, or give fewer chunks.
- **Fewer, not none**: retrieval makes made-up answers rarer. A model can still mix up or add to what it read.

> **More detail.**
>
> - Most of the 120 questions come with the chunks that hold their answers, so "found" is checked without a model. For those that no document answers, the right reply is that it is not known.
> - How to grade the answers themselves is the lesson [Evaluating LLM systems](wiki:llm-evaluation).
> - "Hallucination-Free? Assessing the Reliability of Leading AI Legal Research Tools" (2024) found that legal research tools built on retrieval still gave wrong or unsupported answers to about 1 question in 6 or more.

## Search as a tool

![The model calls search for E-417 on an Aurora 9, reads that bulletin 31 says to fit TW-30418, then calls search again for TW-30418 fitting and gets the 6 steps of manual A9 §9](visuals/rag-tool.json)

The pipeline searches once, with the question's words. When the model may call the search itself, it can search again with what it learned, or not search at all.

- **Two searches**: the second asks about TW-30418, which only the first result named.
- **Its own words**: the model writes the search, here the code and the model, “E-417 Aurora 9”, without the rest of the question.
- **The cost**: each call is another round through the model, so the answer takes longer and costs more.
- **When**: questions that need two facts from two places. A plain question gains little.

> **More detail.**
>
> - This is the simplest **agent**: a model that calls tools in a loop until it can answer. [Tools and agents](wiki:ai-agents) is a lesson of its own.
> - In a well-built assistant, the search tool still checks the asker's permissions: the model chooses the words, not whose documents it may read.
