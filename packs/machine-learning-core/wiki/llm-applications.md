+++
title = "LLM applications"
topics = ["LLM applications"]
overview = "How an application answers from a company's own texts, acts through tools, and is measured and defended"
+++

![An engineer's question to Tidewell's assistant is searched in the company's manuals and job notes, answered by a language model with its source, and may lead to a parts order that waits for a manager](visuals/llmapp-map.json)

Many applications built on a language model at a company answer from its own texts and act in its own systems. The model is one part: around it are a search, a prompt, tools, and tests that say whether its answers are right.

- **Answering**: find the texts that answer a question, then let the model answer from them, with their sources.
- **Acting**: the model calls tools, and a person says yes to what can't be undone.
- **Trusting**: answers are measured on questions with known answers, and guarded against text that gives orders.

> **More detail.**
>
> - In an interview this is often the whole question: design an assistant over a company's documents. The search can matter as much as the model: a model can't use a text it is never given.
> - How a language model works inside is the topic before, [Language models](wiki:language-models). These lessons use a model as it is, and change only what it is given.

## The heat pump company in these lessons

![Tidewell's numbers: 2,000 staff ask 6,000 questions a day, searched in 10 million chunks](visuals/llmapp-tidewell.json)

**Tidewell** is a made-up company that fits and services heat pumps in homes. Its staff ask an assistant about manuals, past jobs and company rules. Its numbers are assumptions, chosen so that you can work everything out in your head.

- **Its staff**: 2,000, of whom 1,400 are engineers who visit homes. They ask 6,000 questions a day.
- **Its texts**: 20,000 documents (manuals, service bulletins, HR policies) in 400,000 chunks, and 9.6 million job notes, one for each visit.
- **Codes**: fault codes such as E-417 and part numbers such as TW-30418, which a word search finds.
- **Who may read what**: everyone reads manuals and policies; managers' guides, with pay bands, only managers.

> **More detail.**
>
> - 4,000 visits a day on 300 working days a year, for 8 years, make 9.6 million job notes, a chunk each. With the 400,000 chunks of documents, 10 million vectors of 768 numbers: 30.7 GB.
> - About 30 documents change each day: new service bulletins, new versions of manuals and of policies, such as the leave policy.
> - The assistant can also act: look up a job, check and order a part, book leave. An order over €250 and every booking of leave wait for a manager's yes.
> - 120 questions with known answers were written by the engineering leads and HR to test the assistant. Most come with the chunks that hold their answers; for the few that no document answers, the right reply is "not known".

## The lessons of LLM applications

- [Prompts and context](wiki:prompts-and-context): what a model really gets, what a change to the prompt does, how a long chat fits the window, and what a cached start saves.
- [Vector search](wiki:vector-search): how the nearest of millions of vectors are found fast, how a word search joins in, and how a search is measured.
- [Retrieval-augmented generation](wiki:retrieval-augmented-generation): how a model answers from documents it is given, and why such an answer can still be wrong.
- [Evaluating LLM systems](wiki:llm-evaluation): how sure a test set makes you, how a model can grade answers, whether a new prompt is really better, and what a public benchmark says.
- [Tools and agents](wiki:ai-agents): how a model asks for tools and a program runs them, what a loop of steps costs, and how to limit it.
- [Prompt injection and guardrails](wiki:prompt-injection-and-guardrails): how a text gives a model orders, and why the checks that hold are the ones around the tools.
