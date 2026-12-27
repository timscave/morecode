+++
title = "Design document extraction"
topics = ["Case studies"]
order = 8
+++

![Invoice H-2291 is read into 11 of its 12 fields and 3 lines; the date 31.11 is no real date, so only that field goes to Linnea](visuals/extract-invoice.json)

**Tallyford** is a made-up accounting firm for 3,000 small businesses. People type in their suppliers' invoices, a million a month; it wants a model to read them. Its numbers are assumptions, and every reading in the pictures is made up.

## Problem framing

![What to ask about Tallyford's invoices, and three things to leave out](visuals/extract-scope.json)

Ask what a person does now, and what a wrong field costs against an empty one.

- **The fields**: 12 an invoice, such as the supplier, its bank account, the due date and the totals; and the lines.
- **Out of scope**: paying the invoices, shop receipts and contracts; ask.

## Metrics

![Assumed €20 a wrong field and €0.10 a person's look: filling costs less than a person from a chance of 0.995 that the field is right](visuals/extract-costs.json)

A wrong field is booked and found weeks later, in a payment or a tax return. An empty one costs a person 10 seconds now.

$$
20(1 - p) < 0.10
$$

Here p is the chance that a field is right, from a calibrated score: above 0.995, filling costs less. That takes a person as always right and every wrong field at €20; a bank account needs a higher bar than a date.

- **So**: fill from 0.995, send a person the rest, and leave empty what isn't on the invoice. The cut-off is [chosen from the costs](wiki:classification-metrics#choosing-the-threshold-from-the-costs), as in [the support assistant](wiki:design-support-assistant#metrics).
- **Before it ships**: fields and invoices right, on checked invoices of suppliers it never saw.
- **Once used**: what people correct, and each month a random set of invoices checked whole, so errors that passed are seen too.

## Data and features

![Assumed: of 100 files, 60 are PDFs with a text layer, 25 scans, 10 phone photos and 5 e-invoices; files hold several pages or several invoices](visuals/extract-inputs.json)

The model reads the text layer where there is one, else the image.

- **Labels**: two years of typed invoices, 24 million, and every correction from now on.

## Model

![New suppliers, assumed: templates read none, a large model 98.9 fields in 100 at €8.25 a thousand invoices in a batch, a small one 96.8 at €1.50](visuals/extract-model.json)

The simplest first: a template for each large supplier, reading fields at fixed places; it knows nothing of a new one.

- **Then a large model**, given the page and a schema. No training: its prompt is chosen on checked invoices.
- **Its score**, calibrated, gives p for each field.
- **The schema** fixes the answer's form, not its truth: a reply that fits it can hold a wrong total.

> **More detail.**
>
> - A photo is straightened, a scan read as an image; an e-invoice is data already and needs no model.
> - Both providers' structured-output pages (checked December 2026) say a reply follows your JSON schema. OpenAI's: business rules the schema can't express are still yours to check. Anthropic's: a refusal or the token limit can end a reply early, and a reply may, rarely, not match.
> - A field that may stay empty must allow `null` in the schema, or the model has to invent a due date.

## Serving and monitoring

![Assumed: 40,000 invoices a working day, 80,000 in the last five of a month](visuals/extract-peak.json)

Nobody waits on a single invoice: a batch, done within a day at half price (assumed), is enough. Month end doubles it.

- **Watched**: the share sent to people, and their corrections; the score is calibrated again each month. People's hours are planned for the double days.

> **More detail.**
>
> - **Kept**: originals as long as the clients' law asks; text and logs 30 days (assumed), read only by those who check.
> - A prompt goes to the provider, whose terms say what it keeps: ask before the first invoice is sent.

## Deep dives

### A field that is wrong is worse than one that is empty

![H-2291's checks without a model: the sums, the VAT number's digits, the account on file, two readings; the date 31.11 fails](visuals/extract-checks.json)

Checks that need no model come first.

- **Sums**: the lines add up to the net, and net + tax = total.
- **Codes**: a real date, a VAT number's check digits where its country has them, an IBAN's two check digits.
- **On file**: the bank account is the supplier's known one.
- **Two readings agree**: the text layer and the image, or two prompts.
- **Closed sums can hide errors**: the supplier and date are in none, and a misread line can come with a net that fits.

![A dot is a band of scores. On month 2 the model's own score fills 99.4% of fields, 1.05% wrong; calibrated on month 1, 69%, 0.10% wrong](visuals/extract-calibration.json)

The model's own score is too sure. [Calibrated](wiki:classification-metrics#calibration) on month 1 and checked on month 2, it fills 69 fields in 100, not 99.

> **More detail.**
>
> - The fields and scores are made up and drawn in the picture's source, one typical seed of 40.
> - AWS Textract's AnalyzeExpense returns invoice fields and line items with a confidence for each: those too are checked on your own invoices.

### When a person has to look

![Assumed hours a month: 20,000 by hand; with the reader 2,000 for fields, 400 for new suppliers, 50 for calls](visuals/extract-people.json)

People look at fields, not invoices, except for new suppliers.

- **Fields under 0.995**: 6 in 100 at 10 seconds, if the checks and two readings lift 94 in 100 over it (assumed); the score alone lifts 69.
- **A new supplier's first three invoices**, checked whole.
- **A changed bank account** is never taken from the invoice: a person calls the supplier on the number on file.
- **In all**: 2,450 hours, about 15 people instead of 125; at 69 fields in 100 filled, 10,800 hours, 67 people.

![If fields err independently, 12 fields at 99% make an invoice fully right 88.6% of the time, 21 values 81.0%; at 99.9%, 98.8%](visuals/extract-document.json)

One wrong field is an invoice to fix. These counts are of the 12 fields; lines are filled when their sum closes with the net, else a person looks. With 3 lines, 21 values make 81 in 100 fully right.

### A large model for everything, or a small one taught by it

![Assumed batch prices: €8,250 a month for the large model on all, €1,500 for a small one, €2,740 with 15 invoices in 100 sent up](visuals/extract-cost.json)

A small model is [taught by the large one](wiki:model-serving#smaller-models): [fine-tuned](wiki:fine-tuning) on its answers once people checked them.

- **It saves** €5,510 a month with the hard ones sent up: new suppliers and low scores.
- **It costs** if it is less sure: each more field in 100 to people is €12,000 a month, so half a field cancels the saving.
- **So the large model ships**; the small one only if, on suppliers kept aside, it sends under 0.4 more fields in 100 to people.
- **Ask first** if the terms allow it: both bar building competing models with their service, OpenAI's except in-house ones that classify data. A lawyer decides.

### A layout never seen before

![Assumed: the small model gets 99.3 fields in 100 on a random split and 96.8 on suppliers kept aside; 3 layouts make 40 of every 100 errors](visuals/extract-suppliers.json)

One supplier's invoices look alike, and a random split puts them on [both sides](wiki:data-splits-and-leakage#the-same-seller-on-both-sides).

- **Split by supplier**, 300 kept aside: the small model falls to 96.8, the large one stays at 98.9.

> **More detail.**
>
> - Grouped by supplier, the errors come mostly from a few layouts: 3 make 40 in 100.

### The whole design

![The whole design: files read by the large model in a batch, checked and scored, fields under 0.995 to people, whose fixes calibrate the score](visuals/extract-design.json)

Checks that need no model, a score that is calibrated, and people for what is left.

> **More detail.**
>
> - **What to say in order**: what a person does now, a wrong field against an empty one, the threshold from the costs, the kinds of file, checks, calibration, a random audit, field against invoice, a small model and its terms, a split by supplier, and fraud on the bank account.
> - **Expect a follow-up on a second language**: the schema stays; check the reader on invoices in it, split by supplier too.
