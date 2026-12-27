+++
title = "Training-serving skew"
topics = ["ML in production"]
order = 3
+++

![Sam's five rentals were 0, 0, 3, 0 and 2 days late: his average is 1.0 in the training job and 2.5 on the server](visuals/skew-average.json)

**Training-serving skew** is a feature worked out one way to train a model and another way when it answers. [Borrowbench](wiki:ml-in-production#the-tool-rental-in-these-lessons)'s rental check shows no error: it answers each request, from numbers it never learned.

- **Two programs**: the training job and the server each work out "average days late", and they can differ on the same renter.
- **No sign**: the offline test looks fine, and bad rentals show only weeks later ([labels come late](wiki:training-data-and-labels#labels-that-come-late)).
- **Not drift**: here two programs disagree today. In drift the world changes under the model, which is the subject of this section's lesson on [monitoring and drift](wiki:monitoring-and-drift).

> **More detail.**
>
> - Sam's table leaves a tool that came back on time empty. The training job counts empty as 0, and SQL's `AVG` skips it.
> - If every value is empty, `AVG` is NULL, not 0. The server here turns that into 0, so a renter who was never late gets the same number in both places, and only then.
> - Other usual causes: another rounding, another time zone, a category that the server has never seen.

## Joined as it is today

![Omar's nightly numbers 0.0, 1.0 and 2.0 and his rentals of Mar 4 and Mar 20: joined as today both get 2.0, joined as it was that day 0.0 and 1.0](visuals/skew-join.json)

To learn from an old request, training needs each number as the server could have read it then. A join on the renter alone takes the newest number, with what happened later.

- **As today**: both rentals get 2.0, the night of Mar 29.
- **As it was that day**: Mar 4 gets 0.0 and Mar 20 gets 1.0, the newest night before each.
- **The leak**: the 2.0 holds the 6 days late of the Mar 20 rental, which came back broken and is the bad rental the check is to learn about. It is a [leak](wiki:data-splits-and-leakage#a-feature-known-only-after-the-answer) in the sense of that lesson: the check learns from it, and the server never has it.
- **The join** is taught in [Design a feature store](wiki:design-feature-store#features-as-they-were-at-the-time).

> **More detail.**
>
> - Omar's earlier returns were on time. The Mar 4 rental came back 4 days late on Mar 11, the Mar 20 one on Mar 27, 6 days late and broken: the claims team rules it a bad rental.
> - So the nights are (0 + 0 + 0) ÷ 3 = 0.0, then (0 + 0 + 0 + 4) ÷ 4 = 1.0, then (0 + 0 + 0 + 4 + 6) ÷ 5 = 2.0.

## How old a number is

![Lea's average days late at 14:20 on Tuesday: 1.0 from the nightly job, 2.0 from a job that runs by the minute and 2.0 worked out in the request](visuals/skew-age.json)

A feature has an age when the server reads it. Training has to be given the number the server would have read, not the freshest one.

- **Nightly**: the job counts at 02:00 and its number can be read from 02:30. At 14:20 it is 11 h 50 min old, and misses her return at 09:10.
- **Each minute**: a job that is always on. Her return is in the number within a minute.
- **In the request**: worked out from her rentals when asked. As fresh as the rentals table, and it takes part of the 50 ms.
- **For training**: if the server reads the nightly number, a row for a 14:20 request gets 1.0, as the newest night before it, and not 2.0.

> **More detail.**
>
> - A fresher number is worth its cost only if the model learned that the number changes within a day.
> - A stream job that stops leaves the server with old numbers while training has fresh ones: see [an offline store and an online one that agree](wiki:design-feature-store#an-offline-store-and-an-online-one-that-agree).

## What it does to the check

![40 renters with the training job's number against the server's, and the check on 5,200 other renters: 3.7% declined on the first, 17.1% on the second](visuals/skew-cost.json)

Skew shows as another check, not as an error. Fit a check on this one feature and give it the server's numbers: it declines 17 renters in 100 and not 4, 4.6 times as many, and a smaller share of them go bad.

- **The check**: a [logistic regression](wiki:logistic-regression) on average days late, fitted on 5,200 renters. Its limit, 3.25 days, declines 1 in 26 of 5,200 others, as Borrowbench declines 400 in 10,400.
- **A sample**: 1 rental in 20 goes bad here, not 1 in 1,000, so that 5,200 renters hold enough bad ones.
- **New renters**: 5,200 more, which fitted and chose nothing, hold 258 bad rentals. Training's numbers decline 191, of whom 48 go bad: [precision](wiki:classification-metrics#precision-and-recall) 25%, and [recall](wiki:classification-metrics#precision-and-recall) 19% of all bad ones. The server's decline 888, of whom 94: 11%, and 36%.
- **The picture**: 40 of them, every 130th. 17 are never late and sit on one dot. 5 of the 40 are declined only on the server's numbers; of all 5,200 it is 13%.
- **Usual**: over 60 more draws, 4 in 100 against 18 declined, precision 21% against 11%, recall 16% against 38%.

> **More detail.**
>
> - Precision is the share of those declined whose rental goes bad. Recall is the share of bad rentals that are declined. Recall rises because so many more are declined: it is another check, with another trade, and not a worse check on every count.
> - The server's number is never below the training job's, so the same limit declines more. Skew the other way would decline fewer, and miss bad rentals.
> - In all 60 draws the server's numbers declined 16 to 23 in 100 and the training job's 3 to 5.

## Finding it by replay

![Eight logged requests worked out by the training job's code and by the server's, which turns an empty average into 0: 3 differ, each with late and on-time returns](visuals/skew-replay.json)

Log what the server read for each request, with its id. Replay those inputs through the training code, and compare its numbers with the server's, feature by feature.

- **Compare each feature**: the share of rows that differ, with a small tolerance for rounding.
- **Look at the rows that differ**: here all have late and on-time returns, so the cause is how an empty value is counted. The server turns an empty average into 0: without that, 6 of the 8 would differ.
- **Run it often**: before a release, and each night on a sample, as in [quality and operations](wiki:design-feature-store#quality-and-operations).

> **More detail.**
>
> - A fault that touches 3 rows in 8 is easy to see. One that touches 3 in 10,000 needs a replay of thousands.
> - A replay finds differences, not mistakes: two programs can be wrong in the same way.

## Ways out

![Three ways to share one thing between training and serving, one code, a store or a log, and what each leaves to the team](visuals/skew-ways.json)

None of them ends skew by itself. Each shares one thing between training and serving, and the rest stays yours.

- **One piece of code**: the same function in both. TensorFlow Transform makes its preprocessing a graph that can go into the serving graph. Such a function works on what the request carries; history must come from a lookup.
- **A feature store**: one definition fills the store that training reads and the one that the server reads. Its code, what "empty" means and how old a number may be are still yours, and the copy to the online store can fail or lag.
- **A log of what the model saw**: the server writes its numbers, and training learns from them. It removes the skew, and keeps the server's bugs, which the model learns too.

> **More detail.**
>
> - Feast puts one set of definitions over an offline and an online store, copies values from the first to the second, and joins each training row to the value as of its event time. A value corrected later can still come back unless told otherwise. It does not choose your definitions.
> - A log has no past for a new feature: weeks of logging come before the first training.
