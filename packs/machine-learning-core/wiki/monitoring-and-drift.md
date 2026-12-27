+++
title = "Monitoring and drift"
topics = ["ML in production"]
order = 5
+++

![The rental check answers every request in time, and the bad rentals it catches fall from 31 in 100 in weeks 11 to 14 to 15 in weeks 25 to 28](visuals/drift-late-answers.json)

A model can get worse while nobody touches it. [Borrowbench](wiki:ml-in-production#the-tool-rental-in-these-lessons)'s rental check answers every request within 50 ms and shows no error, yet over 14 weeks the share of bad rentals it declines falls from 31 in 100 to 15.

- **A sample, not Borrowbench**: the pictures use made-up weeks of 4,000 rentals, 1 in 20 of them bad. Borrowbench's rate is 1 in 1,000, too few bad rentals in a week to see a change.
- **What the dashboard shows**: time, errors and fallbacks, all as before. A server that answers is not a model that is right.
- **What fell**: of 100 bad rentals, the check declined 31 in weeks 11 to 14 and 15 in weeks 25 to 28.
- **Why**: from week 15, more thieves kept a clean history and took dear tools, so days late meant less.
- **Here**: how to see it, and what to alert on. What to do about it is in [retraining and rollout](wiki:retraining-and-rollout).

> **More detail.**
>
> - The check has two features, days late and the tool's value, and declines the 1 request in 26 it likes least. It was fitted on weeks 1 to 8, its limit set on weeks 9 and 10, and scored on later weeks only.
> - Over 40 samples the catch was 31 (26 to 35) in weeks 11 to 14 and 15 (13 to 18) in weeks 25 to 28.

## Three things that change

![Four weeks of each change alone, what changed, and the PSI and share of bad rentals caught of each](visuals/drift-kinds.json)

A model learned a relation between its inputs and a label. The world can change the inputs, how common the label is, or the relation. This is not [training-serving skew](wiki:training-serving-skew): skew is two programs of today that disagree, and drift is the world moving.

- **The inputs**: spring brings more mowers: a [PSI](#this-week-against-last-month) of 0.21, a score of how far the inputs moved. The check still catches 32 of 100 bad rentals, against 31. Inputs moved, and it was as good.
- **How common the label is**: more tools are kept. The ranking still serves, 29 caught against 31.
- **Its [chances](wiki:classification-metrics#calibration) are off**: the check says 5.3 in 100 go bad and 6.9 do, so a deposit worked out from them would be too low.
- **The relation**: thieves look clean. The inputs look the same, PSI 0.00, and the check catches 11 where it caught 31. Here the inputs do not show it; the labels do.
- **Not the bad rate either**: 5.2 in 100 rentals go bad, against 5.3 before.
- **The table**: each change alone, for 4 weeks. "caught" is the share of bad rentals the check declines.

> **More detail.**
>
> - In papers these are covariate shift (the inputs), label shift (how common the label is) and concept drift (the relation).
> - A feature the model gives little weight can move a lot and cost nothing. One it leans on can cost much with a small move.

## This week against last month

![Tool values of last month's 280,000 rentals, then a week with nothing changed, then a week in spring, with PSI 0.0001 and 0.21](visuals/drift-histogram.json)

To see a change of inputs, put this week's histogram of a feature over last month's, in the same bins, and give the difference one number. The **population stability index**, PSI, is one.

- **Last month**: 280,000 rentals, 24 in 100 under €50 and 8 in 100 of €250 or more.
- **A quiet week**, 70,000 rentals, nothing changed: the lines lie on each other, PSI 0.0001.
- **A spring week**: 23 in 100 are €250 or more. PSI is 0.21.
- **Where it comes from**: each bin adds a term. The €250 bin adds 0.041, and the four dearest 0.14 of the 0.21.
- **A rule of thumb** says under 0.1 is little and over 0.25 is much. It is a convention: it knows nothing of your feature, your rows or your model.

> **More detail.**
>
> - PSI is $$\sum_i (b_i - a_i) \ln\frac{b_i}{a_i}$$, with a the share of last month's rentals in bin i and b this week's. Each term is 0 or more.
> - The 9 bins are €50 wide and fixed, the last one 400 and over. Other bins give another number.

## How far it moves when nothing changed

![PSI of a week and a month drawn from the same tool values, by the rentals in the week: the middle and the level that 999 in 1,000 stay under](visuals/drift-noise.json)

With nothing changed, a week still differs from last month by chance, so PSI is above 0, by an amount that depends on the week's rentals. The **level** is the PSI that 999 of 1,000 quiet weeks stay under, and that is where an alert goes.

- **The level** is about 33 divided by the week's rentals, for 9 bins and a last month 4 times as large.
- **In the table**: 0.33 at 100 rentals, 0.036 at 1,000 and 0.00047 at 70,000. The middle is about a quarter of it.
- **The rule of thumb 0.1** fires on 38 of 100 quiet weeks of 100 rentals, and on none at 1,000 or more.
- **A small shift is found with enough rows**: garden tools at 12 in 100 requests, not 10, give 0.0032 at 70,000 rentals, 7 times the level.
- **And lost with few**: the same shift gives 0.012 at 1,000 rentals, under its level of 0.036.
- **A real shift** needs rows too: spring gives about 0.2 at 1,000 rentals, 6 times the level, and at 100 about the level, 0.33.

> **More detail.**
>
> - 4,000 pairs of a week and a month are drawn from the same values for each size. The 4th largest is the level, good to about a fifth, so the table has two digits. A bin with no rentals counts as half a rental.
> - Quiet PSI is close to (1 + 1/4) ÷ n times a chi-squared variable with 8 degrees of freedom, whose 99.9th point is 26.1: about 33 ÷ n.

## Many rows find what does not matter

![A Kolmogorov–Smirnov test finds a small shift in a week of 70,000 rentals and not in one of 1,000, and the check declines 3.85 then 3.88 in 100 requests](visuals/drift-many-rows.json)

A test says whether a difference is there. With enough rows, it says yes to any difference at all.

- **Found**: a week of 70,000 rentals, garden tools 12 in 100 requests, not 10. A two-sample Kolmogorov–Smirnov (KS) test of the tool's value gives p under one in a million.
- **Not found**: the same shift in a week of 1,000 rentals. p was 0.49 in this draw; another draw gives another.
- **Does it matter?** The check declines 3.85 in 100 requests before and 3.88 after: 3 more in 10,000, about 3 a day.
- **A change that does**: spring, 30 in 100, is found even at 1,000 rentals. The check then declines 4.13: about 29 more a day.
- **So**: a test or a PSI over its level says something moved. Draw it. What decides is what the check does, and what claims say.

> **More detail.**
>
> - The KS statistic is the largest gap, over all values, between the two shares of rentals below that value: 0.017 at 70,000.
> - Evidently's data drift page, checked in December 2026, gives, for a numeric column, a KS test when the reference has up to 1,000 rows, and above that the Wasserstein distance with a threshold of 0.1; both can be changed.

## Until the claims come

![On the evening of week 24 final claims reach week 20 and claims of the first week reach week 23; weeks 19 and 20 together catch 23.7 of 100, under the floor of 24.2](visuals/drift-labels.json)

Owners claim up to 28 days after a return ([labels that come late](wiki:training-data-and-labels#labels-that-come-late)), so the newest weeks cannot be scored. Claims of the first week, about 4 in 10 of the bad rentals (assumed), arrive three weeks sooner.

- **Evening of week 24**: final claims reach week 20, first-week claims week 23.
- **A floor**: weeks 11 to 14 caught 30.7 of 100, so the floor is 3 standard errors below, 24.2. Weeks 19 and 20 together caught 23.7: the alarm.
- **Without a label**: PSI stayed under its level in weeks 11 to 24, and the check declined 3.5 to 4.2 in 100. Inputs and the declined share said nothing.
- **Only for what was approved**: a declined request has no outcome, but the picture draws every one as known. With 1 in 10 of them approved at random ([why](wiki:training-data-and-labels#outcomes-only-for-what-was-approved)), weeks 19 and 20 are known to ± 5.6 points, not 2.2.
- **So** a floor 3 of those below is about 14, and 23.7 does not alarm. Pool more weeks: 4 times as many halve the spread.

> **More detail.**
>
> - The floor is p − 3 × √(p(1 − p) ÷ n), with p the share caught in weeks 11 to 14 and n the 447 bad rentals of weeks 19 and 20. The 5.6 is the same share worked out from the explored rentals, each standing for 10.
> - Over 40 samples the alarm on first-week claims is known in week 24 in the middle, and on final claims in week 25. A PSI alarm in weeks 15 to 40 fired in 12 of 40 samples with the change and 10 of 30 without.

## A change of units

![Four renters' average days late, written in days and then in hours, and the PSI and share declined of a spring week and an hours week](visuals/drift-units.json)

An upstream job starts to write a renter's average days late in hours. Every value is 24 times as large, and PSI shouts drift. It is a bug, and the fix is upstream.

- **The numbers**: PSI is 2.81, against spring's 0.21, and the check declines 53 in 100 requests, not 4.
- **The tell**: drift moves some rentals. Spring's tool values are 1.1 to 2.0 times last month's, decile by decile. A unit change moves all of them by one factor: 23 to 24 times.
- **Not plausible**: Dia's average, 3 days, is now 72.
- **Do not retrain**: a model fitted on the new numbers would learn the mistake. Check each feature on arrival: type, unit, smallest and largest value, share empty ([data quality checks](wiki:data-quality-checks)).

> **More detail.**
>
> - The 4 weeks of 4,000 rentals are set against weeks 1 to 8. The ratios are not exactly 24 because the two samples differ.
> - The same bug is a [training-serving skew](wiki:training-serving-skew) if training counts in days and only the server in hours. Here one job feeds both.

## What to page and what to draw

![What pages someone: slow answers, more fallbacks, a feature empty or impossible, the declined share, claims under the floor; and what is only drawn](visuals/drift-alerts.json)

A page needs someone who can act today. Every added alarm also pages on quiet days.

- **Page**: answers near the 50 ms budget, 312 fallbacks a day (the usual is 104), a feature empty or impossible, the declined share off, claims under the floor. Each says what to look at.
- **Draw**: PSI of one feature, the average chance the check gives, a new city, spring's mix of tools, the spread of each feature. Look weekly. A PSI over its level is a reason to look.
- **Why not page all**: if 30 features move independently, each at a level that 99 quiet days in 100 pass, an alarm comes on 26 quiet days in 100. At 999 in 1,000: 3.

> **More detail.**
>
> - 312 is 3 in 100 of the 10,400 requests a day, against 1 in 100. The unit bug trips the declined share. The levels here are assumed: pick them from past quiet weeks.
> - A page that comes each week with nothing to do is ignored by the week it matters. Before a check goes on a page, say what the person who gets it does first.
