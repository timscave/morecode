+++
title = "Design document extraction"
topics = ["Case studies"]
order = 8
+++

![Invoice H-2291 is read into 12 fields and 3 lines; the date 31.11 is no real date, so only that field goes to Linnea](visuals/extract-invoice.json)

**Tallyford** is a made-up accounting firm for 3,000 small businesses. People type in their suppliers' invoices, a million a month; it wants a model to read them. Its numbers are assumptions, and every reading in the pictures is made up.

## Problem framing

![What to ask about Tallyford's invoices, and three things to leave out](visuals/extract-scope.json)

Ask what a person does now, and what a wrong field costs against an empty one.

- **Today**: 72 seconds an invoice by hand, 20,000 hours a month.
- **The fields**: 12 an invoice, such as the supplier, its bank account, the dates and totals; and each line's quantity, price and amount.
- **Out of scope**: paying the invoices, shop receipts and contracts; ask if they're in.

## Metrics

![Assumed €20 a wrong field and €0.10 a person's look: filling costs less than a person from a chance of 0.995 that the field is right](visuals/extract-costs.json)

A wrong field is booked and found weeks later, in a payment or a tax return. An empty one costs a person 10 seconds now.

$$
20(1 - p) < 0.10
$$

Here p is the chance that a field is right, from a calibrated score. Filling it costs less than a person's look when p is above 0.995.

- **So each field is** filled from 0.995, sent to a person below it, and left empty when it isn't on the invoice, as a missing due date.
- **Measured before it ships**: fields right and invoices fully right, on checked invoices of suppliers it never saw.
- **Once used**: what people correct, by field and by supplier.

## Data and features

![Assumed: 6 files in 10 are PDFs with a text layer, 25 scans, 10 phone photos, 5 e-invoices; files hold several pages or several invoices](visuals/extract-inputs.json)

The model reads the page: the text layer where there is one, the image where there isn't.

- **A photo** is straightened, a scan read as an image; an e-invoice is data already.
- **Several pages or invoices**: lines run on to the totals on the last page; a file of several invoices is split first.
- **Labels**: two years of what people typed, 24 million invoices, and every correction from now on.

## Model

![New suppliers, assumed: templates read none, a large model 98.9 fields in 100 at €16.50 a thousand invoices, a small one 96.8 at €1.50](visuals/extract-model.json)

The simplest first: a template for each large supplier, which reads fields at fixed places. It knows nothing of a new supplier.

- **Then a large model**, given the page and a schema of the fields. It isn't trained: its prompt is chosen on checked invoices.
- **Its score**, calibrated on month 1's checked fields, gives p for each field; the 0.995 above decides.
- **The schema** fixes the answer's form, not its truth: a reply that fits it can hold a wrong total.

> **More detail.**
>
> - OpenAI's and Anthropic's pages on structured outputs (December 2026) say their setting makes a reply fit a JSON schema. OpenAI's adds that business rules the schema doesn't express are still the app's to check; Anthropic's, that a refusal or the token limit can end a reply early.

## Serving and monitoring

![Assumed: 40,000 invoices a working day, 80,000 in the last five of a month](visuals/extract-peak.json)

Nobody waits on a single invoice: a batch overnight is enough, and month end doubles it.

- **Watched**: the share sent to people, whose queue doubles at month end too, and their corrections.
- **Calibrated again** each month on newly checked invoices.

> **More detail.**
>
> - **Kept**: originals as long as the clients' law asks; text and logs 30 days (assumed), read only by those who check.
> - A prompt goes to the provider, whose terms say what it keeps: ask before the first invoice is sent.

## Deep dives

### A field that is wrong is worse than one that is empty

![H-2291's checks without a model: the sums, the VAT number's digits, the account on file, two readings; the date 31.11 fails](visuals/extract-checks.json)

A score means something only once it is checked. Checks that need no model come first.

- **Sums**: the lines add up to the net, and net + tax = total.
- **Codes**: a real date, a VAT number's check digits where its country has them, an IBAN's two check digits.
- **The bank account is the one on file** for that supplier.
- **Two readings agree**: the text layer and the image, or two prompts.
- **Sums that close can be wrong**: when the wrong field is in none (the supplier, the date), or when the model writes a misread line and a net that fits it.

![Month 2: the raw score puts 99.4% of fields under 0.5% wrong, and 1.05% are; calibrated, 69% are filled, 0.10% wrong](visuals/extract-calibration.json)

The model's own score is too sure. [Calibrated](wiki:classification-metrics#calibration) on month 1 and checked on month 2, it fills 69 fields in 100, not 99.

> **More detail.**
>
> - The fields and scores are made up and drawn in the picture's source, one typical seed of 40. With the checks and two readings, 94 fields in 100 reach 0.995 (assumed).
> - AWS Textract's AnalyzeExpense returns invoice fields and line items with a confidence for each: those too are checked on your own invoices.

### When a person has to look

![Assumed hours a month: 20,000 by hand; with the reader 2,000 for fields, 400 for new suppliers, 50 for calls](visuals/extract-people.json)

People look at fields, not invoices, except where the reader can't be trusted yet.

- **Fields under 0.995**: 6 in 100, at 10 seconds each.
- **A new supplier's first three invoices**, checked whole.
- **A bank account changed on a familiar invoice** is a known fraud: never updated from the invoice. A person calls the supplier on the number on file.
- **In all**: 2,450 hours, about 16 people instead of 125.

![If fields err independently, 12 fields at 99% make an invoice fully right 88.6% of the time; at 99.9%, 98.8%](visuals/extract-document.json)

The firm feels invoices, not fields: one wrong field is an invoice to fix. Errors that cluster in bad scans leave more invoices fully right at the same field rate.

### A large model for everything, or a small one taught by it

![Assumed prices: €16,500 a month for the large model on all, €1,500 for a small one, €3,975 with 15 invoices in 100 sent up](visuals/extract-cost.json)

A small model is [taught by the large one](wiki:model-serving#smaller-models): [fine-tuned](wiki:fine-tuning) on its answers once people checked them.

- **It saves** €12,525 a month with the hard ones sent up: new suppliers and low scores.
- **It costs** if it is less sure: 2 more fields in 100 to people is €24,000 a month.
- **Ask first** whether the provider's terms allow it: OpenAI's and Anthropic's restrict building competing models with them. Whether a firm's own reader counts is for its lawyers.

### A layout never seen before

![Assumed: the small model gets 99.3 fields in 100 on a random split and 96.8 on suppliers kept aside; 3 layouts make 40 of every 100 errors](visuals/extract-suppliers.json)

One supplier's invoices look alike, and a random split puts them on [both sides](wiki:data-splits-and-leakage#the-same-seller-on-both-sides).

- **Split by supplier**: 300 kept aside. The small model drops from 99.3 to 96.8; the large one, trained on none of them, stays at 98.9.
- **Group the errors by supplier**: 3 layouts make 40 in 100.
- **A new supplier** goes to the large model, its first invoices checked whole.

### The whole design

![The whole design: files read, checked and scored, fields under 0.995 to people, whose corrections train the next model](visuals/extract-design.json)

Checks that need no model, a score that is calibrated, and people for what is left.

> **More detail.**
>
> - **What to say in order**: what a person does now, a wrong field against an empty one, the threshold from the costs, the kinds of file, checks, calibration, field against invoice, a small model and its terms, a split by supplier, and fraud on the bank account.
> - **Expect a follow-up on a second language**: the schema stays; check the reader on invoices in it, split by supplier too.
