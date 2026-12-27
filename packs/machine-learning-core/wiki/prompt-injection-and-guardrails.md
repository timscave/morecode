+++
title = "Prompt injection and guardrails"
topics = ["LLM applications"]
order = 6
+++

![A customer's message in a job note tells the assistant to put key safe codes in the address of a picture; the model obeys, and the engineer's chat window loads the picture and sends the codes to an outside server](visuals/guard-attack.json)

**Prompt injection** is text that gives a model orders its owner never meant it to take. The model takes them because it reads them in the same text as its real instructions.

- **Direct**: the person who types the question writes the orders.
- **Indirect**: the orders are in a text the model reads for the user, such as a web page, a document or a job note. The user never wrote or saw them. For an assistant over a company's texts this often matters most: an attacker only has to put text where it will read it.
- **This lesson is about defence**: no filter, prompt or model is known to stop it fully, so the aim is to limit what an injected order can reach. The picture shows the shape of an attack once, with a made-up note.

> **More detail.**
>
> - The note and the model's answer are made up for the lesson. A real model may follow such a text, ignore it, or mention it. The lesson gives no attack text that is known to work.
> - The OWASP list of risks for LLM applications, in its 2026 edition, defines both kinds in LLM01:2026, Prompt Injection.
> - That a customer's message can end up in a job note, and that job notes hold key safe codes, are assumptions about [Tidewell](wiki:llm-applications#the-heat-pump-company-in-these-lessons).

## One text, no wall

![Tidewell's instructions, the engineer's question and a customer's message are lines of one text, and the marks that say where each line came from are text too](visuals/guard-text.json)

The model reads one text. Tidewell's instructions, the engineer's question and the customer's message in a note are lines of it, and each is only tokens.

- **Marks are text too**: chat formats mark where each part came from (system, user, tool), and models are trained to give those marks weight. A mark is more text in the same stream, and nothing enforces it.
- **No parameterised query**: a database can be told “this is data, never run it”. A model predicts the next token from all the text before it, so it has no such switch.
- **Training helps, but doesn't close it**: marking where a text came from lowers the success of attacks written without knowing the marks. An attacker who knows them can copy them.
- **Who says so**: the OWASP list (LLM01:2026) and the UK National Cyber Security Centre (December 2025) both say a model makes no clean separation of instructions from data.

> **More detail.**
>
> - The NCSC adds that this makes prompt injection unlike SQL injection, which is fixed at its root by parameterised queries. It advises reducing the risk and the impact, not waiting for a fix.

## Three things together

![Tidewell's tasks, summary, leave and manuals, each with two of private data, untrusted text and a way out, and what each task cuts](visuals/guard-trifecta.json)

An injected order does the most harm when the agent can act on it, here by reading private data and sending it out. That takes three things together: private data, untrusted text and a way out. A blog post named them the “lethal trifecta” in June 2025.

- **Private data**: what the user's session can read. Every Tidewell engineer reads every job note, with names, phones and key safe codes (assumed), so this is on whenever job notes are in reach.
- **Untrusted text**: any text that someone you don't control can write, such as a customer's message, a supplier's bulletin or a web page.
- **A way out**: anything that sends data where an attacker can read it. People forget a link or picture in the answer that the chat window loads, with the data in its address; a search query sent to a search engine; a tool that writes where others read.
- **Cut one**: each of Tidewell's tasks keeps two of the three. Leave keeps its way out, a booking a manager reads, and cuts the untrusted text. Each task runs in its own session.
- **Fewer than three**: an order can still do harm, such as ordering a part or misleading the reader. The three together are what leaks private data.

> **More detail.**
>
> - Meta AI's “Rule of Two” (2025) is the same idea as a rule: an agent should have at most two of untrusted input, sensitive data, and the power to change something or send data out. With all three, it should not run on its own: a person approves, or another reliable check does.
> - Which task cuts what is Tidewell's design for the lesson, not a measurement.

## Take away the way out

![The same injection: the model obeys, the program checks the answer and removes the picture that points outside Tidewell, and the chat window shows text only, so no codes leave this way](visuals/guard-exit.json)

With the picture's way out closed, the same injection can still fool the model, but the codes can't leave that way. Here the program checks the answer before it is shown. Other exits stay open until they are closed too.

- **Allow, don't block**: keep a picture or link only if it points to Tidewell's own hosts. A list of bad addresses can't name them all.
- **The model is still fooled**: its answer may mislead. The check limits where that reaches, not whether it happens.
- **Other exits**: a search tool that sends the model's words outside, and an order tool with a free-text note that a supplier reads. Give the order tool a part number and a count, and no free text.
- **On the list**: OWASP calls the missing check LLM10:2026, Improper Output Handling.

> **More detail.**
>
> - OWASP's own example for LLM01:2026 is a summary of a web page where the model adds an image whose address carries the private conversation. The user sees only the picture.

## Checks around the model

![Checks before the model, after it and around its tools, each marked as a rule or a guess](visuals/guard-layers.json)

Checks go in three places, and their kind matters more than their place. A **rule** is code and acts the same whatever the model wrote. A **guess** is a classifier or a model reading the text, and a text it was not built for can get past it.

- **Before the model**: strip hidden characters, cap the size. A filter that flags texts giving orders is a guess.
- **After it**: links to own hosts only, an answer that must fit its format. A second model that reads the answer is a guess.
- **Around the tools**: the user's rights, caps, a person's yes. They judge the call, not the text that led to it, so rewording that text changes nothing. A call the user may make still passes, so what can't be undone also waits for a yes.
- **Design for the bypass**: OWASP's advice, as with [caps](wiki:ai-agents#limits) and [a person's yes](wiki:ai-agents#before-what-cant-be-undone), is to assume the model's boundary will be bypassed, and to limit what it may do and what its output may reach.

> **More detail.**
>
> - The NCSC makes the same point: protections should be more deterministic safeguards that constrain what the system can do, not only attempts to keep bad text from the model.

## The tool checks the user's rights

![Ana signs in; her call to book leave is booked for her and waits for her manager; a call naming Tom is refused by the tool, which compares him with the session's user](visuals/guard-rights.json)

A tool must check who is asking, and the model's words are no proof of that. The program keeps the user from the sign-in and sends it with every call.

- **The user from the session**: the tool takes the user from there, never from words the model wrote.
- **A named person**: a tool that takes a name, such as a manager booking for their team, compares it with what the session may do, and refuses if it doesn't fit. A call inside the user's rights still goes through, up to its yes.
- **A refusal that says what is allowed**: “You can book leave for yourself only.” The model can pass that on, and it learns nothing it may not read.
- **The tool's own access**: its credentials reach only what this user may read. For the search, [permissions are checked in the search](wiki:retrieval-augmented-generation#two-pipelines).

> **More detail.**
>
> - OWASP's Excessive Agency, LLM03:2026, lists a tool that reads one user's documents with an account that can reach everyone's.

## What a filter catches

![A filter that catches 99 attacks in 100 and stops 1 real question in 100: of 69.8 questions stopped a day, 14% are attacks; one attacker's chance of getting through grows with the tries](visuals/guard-filter.json)

A filter reads texts and flags those that look like attacks. Assume Tidewell's catches 99 attacks in 100 and wrongly stops 1 real question in 100, on a day when 10 of its 6,000 questions reach a text with an attack.

- **Through**: of 10 attacks a day, 0.1 gets past: 36.5 a year.
- **Stopped**: 59.9 real questions a day and 9.9 attacks: 14% of what it stops is an attack. Rare attacks and a few false alarms make this: the [base rate argument](wiki:classification-metrics#what-many-harmless-listings-change) again.
- **Many tries**: if each try is caught with a chance of 0.99, independently, the chance that all are caught is 0.99 multiplied once for each try. After 69 tries, at least one gets through with chance 50%.
- **Tries aren't independent**: an attacker sees what is blocked and changes the text. In the paper “The Attacker Moves Second” (2025), adaptive attacks got past 12 recent defences, above 90% of the time for most, though most of them had reported almost none in their own tests.
- **Who says so**: OWASP (LLM01:2026) says no reliable prevention exists today, and the NCSC that prompt injection may never be totally mitigated. A filter is one layer.

> **More detail.**
>
> - The rates and the 10 attacks are assumptions. A catch rate measured on known attacks says little about new ones.

## Personal data

![Where personal data goes, a prompt, a log and a tuning set: what to leave out of each, how long it is kept and who reads it](visuals/guard-personal.json)

The assistant moves personal data through prompts, logs and training sets. For each, decide what to leave out, how long to keep the rest, and who may read it. This isn't legal advice: whoever answers for Tidewell's data decides what the law asks.

- **Prompts**: send only the fields a question needs. A parts order needs the model, the fault code and the job id, not the customer's phone or key code.
- **Logs**: keep the tool, the ids and the outcome, not the text of notes or answers. Keep them for a set time, 30 days here (assumed), and let few read them: 3 people on call (assumed).
- **A tuning set**: a model trained on a text can repeat it, and a person's text is hard to take out again. Leave personal data out before training.
- **The rights of the source**: a log of an answer holds what the engineer was shown, so it is as private as the notes.

> **More detail.**
>
> - In the EU's GDPR, Article 5 asks that personal data be limited to what is necessary for its purpose and kept no longer than necessary for it. Other laws differ.
> - OWASP's LLM02:2026, Sensitive Information Disclosure, covers what an application reveals in its answers.
> - A prompt goes to whoever runs the model, and its provider's terms say what it keeps. [Privacy and access](wiki:privacy-and-access) in Data engineering covers masking, deleting and least privilege.
> - [A support assistant](wiki:design-support-assistant) puts these checks to work with the rest of the topic.
