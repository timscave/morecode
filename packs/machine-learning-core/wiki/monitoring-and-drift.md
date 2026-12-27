+++
title = "Monitoring and drift"
topics = ["ML in production"]
order = 5
+++

![The rental check answers every request in time, and the bad rentals it catches fall from 31 in 100 in weeks 11 to 14 to 15 in weeks 25 to 28](visuals/drift-late-answers.json)

A model can get worse while nobody touches it. [Borrowbench](wiki:ml-in-production#the-tool-rental-in-these-lessons)'s rental check answers every request within 50 ms, shows no error, and over 14 weeks the share of bad rentals it declines falls from 31 in 100 to 15.

- **What the dashboard shows**: time, errors and fallbacks, all as before. A server that answers is not a model that is right.
- **What fell**: of 100 bad rentals, the check declined 31 in weeks 11 to 14 and 15 in weeks 25 to 28. It was fitted on weeks 1 to 8, its limit set on weeks 9 and 10, and scored on later weeks only. Over 40 samples it was 31 (26 to 35) and 15 (13 to 18).
- **Why**: from week 15, more and more thieves kept a clean history and took dear tools, so days late meant less than it did.
- **Here**: how to see it, and what to alert on. What to do about it is in [retraining and rollout](wiki:retraining-and-rollout).

> **More detail.**
>
> - A sample: 4,000 rentals a week, of which about 1 in 20 go bad, so that each week holds enough of them to count. Borrowbench's rate is 1 in 1,000, which is 70 bad rentals a week, too few to see a change from one week to the next.
> - The check has two features, days late and the tool's value, and declines the 1 request in 26 it likes least.

## Three things that change

![Four weeks of each change alone: PSI, the share declined, the share of bad rentals caught, the chance the check says and the bad rate](visuals/drift-kinds.json)

A model learned a relation between its inputs and a label. The world can change the inputs, how common the label is, or the relation. This is not [training-serving skew](wiki:training-serving-skew): skew is two programs of today that disagree, and drift is the world moving.

- **The inputs**: spring brings more mowers. Tools of €250 or more go from 8 in 100 requests to 23. The check declines 4.1 in 100 instead of 3.8 and catches 32 of 100 bad rentals instead of 31. Inputs moved, and the check was as good.
- **How common the label is**: more tools are kept. The check still says 5.3 in 100 go bad, and 6.9 do. Its ranking serves (29 caught against 31), its chances do not: a deposit worked out from them would be too low.
- **The relation**: thieves look clean. The inputs look the same, PSI 0.00 and a bad rate of 5.2 against 5.3, and the check catches 11 where it caught 31. A model can get worse with inputs that look the same. Only labels show it.
- **The table** is each change alone, in full, for 4 weeks. PSI says how far a feature moved, as the next section shows; "caught" is the share of bad rentals declined, "said" the average chance the check gives, "bad" what happened.

> **More detail.**
>
> - In papers these are covariate shift (the inputs), label shift (how common the label is) and concept drift (the relation).
> - Over 40 samples the middle caught is 31, 32, about 28 and 11, and the bad rate 5.2, 5.5, 7.1 and 5.1 in 100.
> - A feature the model gives little weight can move a lot and cost nothing, as the tool's value did. One it leans on can cost much with a small move.

## This week against last month

![Tool values of last month's 280,000 rentals, then a week with nothing changed, then a week in spring, with PSI 0.0001 and 0.21](visuals/drift-histogram.json)

To see a change of inputs, put this week's histogram of a feature over last month's, in the same bins, and give the difference one number. The **population stability index**, PSI, is one.

- **Last month**: 24 in 100 rentals are under €50, 42 are €50 to €100, and 8 are €250 or more.
- **A week with nothing changed**, 70,000 rentals: the lines lie on each other, PSI 0.0001.
- **A week in spring**: 23 in 100 are €250 or more. PSI is 0.21.
- **Where it comes from**: each bin adds a term. The four dearest bins add 0.14 of the 0.21.
- **A rule of thumb** quoted for PSI says under 0.1 is little and over 0.25 is much. It is a convention: it knows nothing of your feature, your rows or your model.

> **More detail.**
>
> - PSI is $$\sum_i (b_i - a_i) \ln\frac{b_i}{a_i}$$, with a the share of last month's rentals in bin i and b this week's. Each term is 0 or more, and grows with the change of that share.
> - The bins are €50 wide and fixed. Other bins give another number.

## How far it moves when nothing changed

![PSI of a week and a month drawn from the same tool values, by the rentals in the week: the middle and the level 999 in 1,000 stay under](visuals/drift-noise.json)

With nothing changed, a week still differs from last month by chance, so PSI is above 0. By how much depends on the rentals in the week, and that sets where an alert goes.

- **70,000 rentals**: the middle is 0.0001, and 999 of 1,000 quiet weeks stay under 0.0005.
- **1,000 rentals**: 0.0093 and 0.0357. **100 rentals**: 0.0853 and 0.3321.
- **The level** is about 35 divided by the rentals of the week, for 9 bins and a last month 4 times the week. 0.1 would fire on 38 of 100 quiet weeks of 100 rentals, and on none of 4,000 at 1,000 or more.
- **A small shift**: a week of 70,000 with garden tools at 12 in 100 requests, not 10, has PSI 0.0032, 7 times its level and 31 times under 0.1. At 1,000 rentals the same shift gives 0.0122, under its level of 0.0357: lost in the noise.
- **A real shift** needs enough rentals: spring gives 0.22 at 1,000, far over 0.0357, and 0.32 at 100, under 0.3321.

> **More detail.**
>
> - 4,000 pairs of a week and a month are drawn from the same values for each size. The 4th largest is the level. A bin with no rentals counts as half a rental.
> - Quiet PSI is close to (1 + 1/4) ÷ n times a chi-squared variable with 8 degrees of freedom (9 bins less 1), whose 99.9th point is 26.1: 32.7 ÷ n.

## Many rows find what does not matter

![A Kolmogorov–Smirnov test finds a small shift in a week of 70,000 rentals and not in one of 1,000, and the check declines 3.85 then 3.88 in 100 requests](visuals/drift-many-rows.json)

A test says whether a difference is there. With enough rows, it says yes to any difference at all.

- **Found**: a week of 70,000 rentals, garden tools 12 in 100 requests, not 10. A two-sample Kolmogorov–Smirnov test of the tool's value gives p under 1e-6.
- **Not found**: the same shift in a week of 1,000: p is 0.49.
- **Does it matter?** The check declines 3.85 in 100 requests before and 3.88 after: 3 more in 10,000, about 3 a day.
- **A change that does**: spring, 30 in 100, is found even at 1,000 rentals, and the check declines 4.13: about 29 more a day.
- **So**: a test or a PSI over its level says something moved. Draw it. What decides whether to act is what the check does and what claims say.

> **More detail.**
>
> - The Kolmogorov–Smirnov statistic is the largest gap, over all values, between the two shares of rentals below that value: 0.017 here at 70,000.
> - Evidently's data drift page of December 2026 gives, for a numeric column, a Kolmogorov–Smirnov test when the reference has up to 1,000 rows, and above that the Wasserstein distance with a threshold of 0.1; both can be changed.

## Until the claims come

![On the evening of week 24 final claims reach week 20 and claims of the first week reach week 23; weeks 19 and 20 together catch 23.7 of 100, under the floor of 24.2](visuals/drift-labels.json)

Owners claim up to 28 days after a return ([labels that come late](wiki:training-data-and-labels#labels-that-come-late)), so the newest weeks cannot be scored. Something has to be watched meanwhile.

- **Evening of week 24**: final claims reach week 20. Claims of the first week, 4 in 10 of the bad rentals (assumed), reach week 23: more points, each noisier.
- **A floor**: weeks 11 to 14 caught 30.7 of 100. Weeks 19 and 20 together hold 447 bad rentals, and a share of that many wanders about 2.2 points by chance. The floor is 3 of those below: 24.2. They caught 23.7: the alarm. The change began in week 15.
- **How soon**: over 40 samples the alarm on first-week claims is known in week 24 in the middle (half of them from 23 to 26), and on final claims in week 25 (23 to 26). About a week, and noisier.
- **Without a label**: the inputs and the share declined said nothing. In weeks 11 to 24 PSI stayed under its level (0.0064 for the tool's value, 0.0047 for days late) and the check declined 3.5 to 4.2 in 100. Over 40 samples, an alarm on PSI in weeks 15 to 40 fired in 12, as often as with no change (10 of 30 runs).
- **Only for what was approved**: claims exist for rentals that happened. The 1 in 10 of the requests it would decline, approved at random, fills the gap ([outcomes only for what was approved](wiki:training-data-and-labels#outcomes-only-for-what-was-approved)).

> **More detail.**
>
> - The floor is p − 3 × √(p(1 − p) ÷ n), with p the share caught in weeks 11 to 14 and n the bad rentals of the two weeks. In 30 runs with no change it fired on final claims in 2 and on first-week claims in 3.
> - The levels of PSI are the 2nd largest of 300 quiet weeks of 4,000 rentals against 8 weeks.

## A change of units

![Four renters' average days late, written in days and then in hours, and the PSI and share declined of a spring week and an hours week](visuals/drift-units.json)

An upstream job starts to write a renter's average days late in hours. Every value is 24 times as large. PSI shouts drift. It is a bug, and the fix is upstream.

- **The numbers**: PSI is 2.81 against spring's 0.21, and the check declines 53.3 in 100 requests, not 3.8.
- **The tell**: drift moves some rentals. Spring's tool values are 1.1 to 2.0 times last month's, decile by decile. A unit change moves all of them by one factor: 23.0 to 23.8 times, about 24.
- **Not possible**: Dia's average, 3 days, is now 72.
- **Do not retrain**: a model fitted on the new numbers would learn the mistake and mix two units in its data. Check each feature on arrival: type, unit, smallest and largest value, share empty ([data quality checks](wiki:data-quality-checks)).

> **More detail.**
>
> - The 4 weeks of 4,000 rentals are set against weeks 1 to 8. The ratios are not exactly 24 because the two samples differ.
> - The same bug is a [training-serving skew](wiki:training-serving-skew) if training counts in days and only the server in hours. Here the job feeds both.

## What to page and what to draw

![What pages someone: slow answers, more fallbacks, a feature empty or impossible, the declined share, claims under the floor; and what is only drawn](visuals/drift-alerts.json)

A page needs someone who can act today. Every added alarm also pages on quiet days.

- **Page**: answers near the 50 ms budget, 312 fallbacks a day against the usual 104 (3 in 100 of 10,400 requests, not 1), a feature empty or impossible, the declined share 1 point off, claims under the floor. Each says what to look at. The unit bug trips the declined share.
- **Draw**: PSI of one feature, the average chance the check gives, a new city, spring's mix of tools, the spread of each feature. Look weekly. A PSI over its level is a reason to look.
- **Why not page all**: 30 features checked daily, each at a level that 99 quiet days in 100 pass, make an alarm on 26 quiet days in 100. At 999 in 1,000: 3.
- **The levels** here are assumed. Pick them from past quiet weeks, as above.

When an alarm fires, what to do is in [retraining and rollout](wiki:retraining-and-rollout).

> **More detail.**
>
> - A page that comes each week with nothing to do is ignored by the week it matters.
> - Before a check goes on a page, say what the person who gets it does first.
