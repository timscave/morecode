+++
title = "Design fraud detection"
topics = ["Case studies"]
order = 1
+++

![Payment P-58213 of €84 comes to Paywren; it reads four features, the model says 2.6 in 100, and the payer's bank asks them to confirm](visuals/fraud-payment.json)

**Paywren** is a made-up payment service: online shops send it 200,000 card payments a day. It has 100 ms to **accept**, **refuse** or **question** each, which asks the card's bank to check the payer in its app. Its numbers are assumptions.

## Problem framing

![What to ask about Paywren's check, and three things to leave out](visuals/fraud-scope.json)

Ask first who pays for each mistake: Paywren pays back each fraud it accepts, and a shop loses a sale for each good payer it refuses.

- **The prediction**: the chance that a payment uses a stolen card.
- **The decision**: accept, question or refuse.
- **Out of scope**: refunds, stolen accounts and bank transfers; ask if they're in.

> **More detail.**
>
> - Good questions: can a shop set its own thresholds? Does a person ever look before the answer? Here no: in 100 ms nobody can. People look afterwards (Serving and monitoring).
> - [Borrowbench's rental check](wiki:ml-in-production#the-tool-rental-in-these-lessons) is close to this, with two answers and no bank to ask. Its lessons use the same words: a rare class, late labels, outcomes only for what was approved.

## Metrics

![On day 7, accepting every payment is right 99.90% of the time and costs €20,000; the model is right 99.92% and costs €9,640](visuals/fraud-accuracy.json)

With 1 fraud in 1,000, accepting everything is right 99.90% of the time. Count each mistake in euros instead, as in [choosing the threshold from the costs](wiki:classification-metrics#choosing-the-threshold-from-the-costs).

- **A fraud accepted**: €100, the amount paid back and the bank's fee.
- **A good payer refused**: €20, a lost sale and maybe a customer.
- **A question**: €2 for a good payer, who gives up with a chance of 0.1. €10 for a fraudster, the part Paywren still pays on average (assumed): a confirmed payment usually moves the dispute to the bank.
- **Once it is used**: the euros paid back for fraud each week.

> **More detail.**
>
> - With 3-D Secure, the bank's check of the payer, the move of a dispute to the bank is likely but not certain. With a fraudster's cost F, refusing pays from 18/(18 + F): 64 in 100 at €10, 90 at €2. At €0 the question beats refusing at every chance, and there is one threshold.
> - Offline, report precision and recall at the thresholds you use, and the average precision rather than the AUC, which [stays the same when many more good payments arrive](wiki:classification-metrics#what-many-harmless-listings-change) while precision falls.
> - The model here refuses from a chance of 1 in 6. It refuses 196 payments: 119 frauds, so a precision of 61% and a recall of 60%.

## Data and features

![P-58213's four features and where each comes from: a nightly job, a stream job and the payment itself; its label comes from a dispute](visuals/fraud-features.json)

One payment is one row, and a day has 200,000 rows with 200 frauds.

- **The amount against the card's usual**, in doublings: 1 is twice it, from a nightly job.
- **The card's payments in the ten minutes before**, from a stream job.
- **A device new to the card, and a card from another country** than the connection.
- **The label**: fraud when the payer's bank opens a dispute.

> **More detail.**
>
> - Store each feature with the payment, as it was read. Training reads that copy, so it learns from what the model saw (see [training-serving skew](wiki:training-serving-skew#joined-as-it-is-today)).
> - A real check has hundreds: the shop, the card's bank, the email's age. Four keep the pictures readable.

## Model

![The cost of day 7: accept all €20,000, a rule €16,780, the model with two answers €9,640, with three €7,036](visuals/fraud-models.json)

A rule by hand first, then a model trained on days 1 to 5, their labels taken as known. The costs are of day 7, which it never saw.

- **The rule**: refuse a new device from another country, for at least twice the usual amount. It saves about a sixth.
- **The first model**: a [logistic regression](wiki:logistic-regression) on the four features. With three answers it saves nearly two thirds.
- **Next**: [boosted trees](wiki:gradient-boosting#boosted-trees-on-tables), kept if they win on a later day.

> **More detail.**
>
> - The payments are made up, and so is how frauds differ. The model is really trained on them: 1,000 frauds and 9,990 good payments.
> - Here the labels of days 1 to 5 are taken as known. In use they would be 60 days old, so the model would see a new trick 60 days late: that is why the early warnings below matter.
> - Over 100 seeds, three answers cost about €7,000 on day 7 (half of the seeds between €6,500 and €7,500). The seed shown costs €7,036.

## Serving and monitoring

![Paywren's 100 ms: 30 of network, 20 to read features, 15 for the model, 10 for rules, 5 to log, and 20 to spare](visuals/fraud-budget.json)

The parts of the 100 ms add up, and a late part gets a [fallback](wiki:model-serving#when-the-model-is-late).

- **[Trained again](wiki:retraining-and-rollout#when-to-train-again) each week**, on payments whose disputes are mostly in.
- **Between two models**: an analyst ships a rule or a block list in minutes when a new trick shows. People review some questioned payments afterwards: labels weeks before a dispute.
- **Watched**: within minutes the shares refused and questioned; within days warnings, then disputes, by shop and country.

> **More detail.**
>
> - The parts are assumed. Measure the slowest 1 in 100 payments too: [their parts don't add up](wiki:model-serving#a-requests-50-ms).
> - A refused share that doubles overnight can be a broken feature as well as a wave of fraud: look at the features first, as in [a change of units](wiki:monitoring-and-drift#a-change-of-units).

## Deep dives

### One fraud in a thousand

![Trained on 1 good payment in 100, the model says 0.724 for P-58213, which is 2.6 in 100 corrected back; on day 6 the frauds it expects in each answer are close to those there were](visuals/fraud-sample.json)

Keep every fraud and 1 good payment in 100: training is about 90 times smaller, and what the model says comes out too high. [Correct it back](wiki:training-data-and-labels#one-in-a-thousand) before a threshold reads it.

$$
p = \frac{q}{q + 100(1 - q)}
$$

Here q is what the model says (0.724 for P-58213), and p the chance for a real payment (0.026).

- **Check it on a day it didn't train on**, one day only: on day 6 it expects 67 frauds among those it questions, and there were 70.

> **More detail.**
>
> - Five days hold 1,000 frauds and 999,000 good payments, and the sample keeps 9,990 of the good ones.
> - With four features, all the payments would train fine too. Sampling here saves training time; the correction keeps the chances right.
> - [Ad click prediction](wiki:design-ad-click-prediction#a-chance-that-is-money) corrects its sampled chances the same way.

### Labels that come weeks later

![Assumed: of a day's frauds, disputes show 65 in 100 within 30 days, 90 within 60 and nearly all within 120; early warnings show 60 within 7 days](visuals/fraud-labels.json)

A fraud is known when the payer's bank opens a dispute, usually within 120 days. The newest payments look clean only because their disputes haven't come.

- **Train on payments 60 days old or more**: 9 frauds in 10 are known, and 1 is still marked good.
- **Early fraud warnings** usually come before disputes: use them to [see a new trick early](wiki:monitoring-and-drift#until-the-claims-come).

> **More detail.**
>
> - The shares in the picture are assumed. Measure them from past disputes.
> - Card issuers report suspected fraud to the networks, and payment services pass these warnings on, usually before a dispute. A warning is not a dispute, but some become one.

### A wrong refusal costs a customer

![The cost of each answer against the chance of fraud: accept is cheapest below 2.2 in 100, question up to 64, refuse above](visuals/fraud-costs.json)

For a chance p, accept costs 100p, question 10p + 2(1 − p), and refuse 20(1 − p). The cheapest changes twice, so there are two thresholds.

- **Question from 2.2 in 100**, where accepting and questioning cost the same: p = 2/92.
- **Refuse from 64 in 100**, where questioning and refusing do: p = 18/28.

![Day 7 with three answers: 199,148 accepted with 48 frauds, 764 questioned with 71, 88 refused with 81, €7,036 in all](visuals/fraud-answers.json)

The question takes the doubtful middle.

### The last ten minutes

![A stream job keeps card …7302's payments of the last ten minutes; P-58213 reads 1, and that 1 is logged with the payment for training](visuals/fraud-window.json)

A stolen card is often tried several times in minutes. A stream job keeps each card's recent payments, and [the count falls as one gets old](wiki:design-feature-store#a-feature-that-is-minutes-old).

- **Log what the check read**: counted again later, the count would include payments that reached the stream late.

### Payments you never learn about

![Of day 7's 88 refused payments, letting each through with a chance of 0.05 is 4.4 a day on average and costs €398, €145,270 a year](visuals/fraud-unseen.json)

A refused payment gets no dispute, so the next model never learns whether it was fraud. Let a few through at random to find out.

- **Each with a chance of 0.05**, among payments only the model refused, and counted 20 times in training, as in [outcomes only for what was approved](wiki:training-data-and-labels#outcomes-only-for-what-was-approved).
- **The price**: the frauds let through are paid back, less the sales kept. [Video recommendations](wiki:design-recommendations#what-it-chose-to-show) explore the same way.

> **More detail.**
>
> - Counting 20 times gives a fair view of the refused payments only if every one had the same, known chance. Payments refused by a law or a block list can't be let through. Four frauds a day make the weight noisy.
> - The weights multiply: a good payment let through counts 20, and is kept in the 1-in-100 sample like any good payment, so the correction back still divides by 100.
> - Stripe's Radar documentation says it changes the reported risk score of a small share of payments, to measure its models and gather data for later ones.

### The whole design

![The whole design: shops, the check with its features and model, a payment log, and disputes from the banks that train the next model each week](visuals/fraud-design.json)

Three answers from one [calibrated](wiki:classification-metrics#calibration) chance, features logged as they were read, and labels that come late.

> **More detail.**
>
> - **What to say in order**: the costs of each mistake, why accuracy is no measure, a rule then a model, sampling and correcting back, two thresholds from the costs, fresh features logged, late labels, rules between models, and a random share let through.
> - **Expect a follow-up on a new shop** with no history: features of the card and the device still work; the shop's own rate starts at the average.
> - **Expect a follow-up on fairness**: a feature such as the country can turn away a group of good payers. Measure the refused share by group.
