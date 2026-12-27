+++
title = "Retraining and rollout"
topics = ["ML in production"]
order = 6
+++

![Two versions of the rental check: v6 fitted on weeks 1 to 8 and v7 on weeks 23 to 28, with the code, data, limit and what each caught, and the four things to keep to go back to a version](visuals/rollout-version.json)

[Monitoring](wiki:monitoring-and-drift) says the rental check got worse. The answer is a new model, and a new model is a change to a live system, so it goes out in steps and can come back.

- **A sample, not Borrowbench**: the weeks are the made-up ones of the [monitoring lesson](wiki:monitoring-and-drift), 4,000 rentals, 1 in 20 of them bad. Borrowbench's rate is 1 in 1,000.
- **A version** is a name for everything that made the answers: the code, the data weeks, the settings and its **limit**, the score above which it declines (1 request in 26 here).
- **v6** is the check of weeks 1 to 8. **v7** is fitted on weeks 23 to 28, after the change began in week 15, and approved by the claims lead.
- **Scored on weeks 29 and 30**, which neither has seen and whose claims are in: v6 catches 11 of 100 bad rentals and v7 16.
- **A limit goes with its model**: −1.4 for v6 and −1.7 for v7, as the section on going back shows.

> **More detail.**
>
> - The limit is set on the latest requests with no label: it declines the 1 request in 26 the model likes least.
> - Over 20 samples v7 was ahead each time: 11 (8 to 15) against 15.5 (12 to 21).

## Checks before anyone sees it

![v6 and v7 on the same rentals: caught 11 and 16 of 100 bad, garden tools 12 and 40, other tools 10 and 7, declined 4.2 and 3.9, and the rule each has to pass](visuals/rollout-checks.json)

A new version passes checks that were written before it was trained. They cost nothing in front of a renter.

- **Caught**: 16 of 100 bad rentals against 11, on weeks 29 and 30.
- **Garden tools** of €250 or more: 12 caught and 40, of 107 bad rentals.
- **Other tools**: 10 caught and 7, of 318 bad rentals. The slices were named before.
- **Declined**: on weeks 35 and 36, which neither limit was set on, v6 declines 4.2 in 100 requests and v7 3.9, against 1 in 26 (3.85).
- **Time and features**: p99 on a copy, and 1,000 past requests replayed, each equal to the old path. Both rows are assumed.
- **The rule**: a slice may lose under 5 points. Other tools lose 3, so v7 passes.
- **But** on the same bad rentals the loss is 3.1 ± 2.3 points, so 5 is not ruled out: the rule is a decision, not a result.

> **More detail.**
>
> - On the other tools, 12 bad rentals were declined only by v6 and 2 only by v7. The ± is 1.96 × √(12 + 2) ÷ 318, in points.
> - The slice rule is the one of [better on average, worse for some](wiki:offline-and-online-evaluation#better-on-average-worse-for-some).

## Shadow, then 1%, then all

![v7 first answers every request without deciding any, and then decides for 1%, 10%, 50% and all of them, while v6 stays stored](visuals/rollout-stages.json)

A new version meets the real requests in steps, each wider than the last, and each can stop.

- **Shadow**: v7 answers every request, its answers are logged, and nobody sees them. In week 34 it differs from v6 on 134 of 4,000 requests.
- **What shadow can see**: v7 would decline 59 that v6 approved. Those rentals happened, so they have labels.
- **What it cannot see**: v6 declined 75 that v7 would approve. No rental, no label: no log says what those renters would have done.
- **1%**: v7 decides for 104 requests a day. A crash shows in hours; 5 fallbacks in 100, not 1, take 2.2 days.
- **10%, 50%, all**: 1,040 requests a day, then half, then every request. v6 stays stored while claims are still to come.

> **More detail.**
>
> - Over 20 samples the two differ on 3.0 of 100 requests (2.0 to 3.8).
> - In KServe's Standard deployment mode a canary is an entry of `spec.canary` with a `trafficPercent`, and removing the entry before promotion rolls back.

## What a small share can see

![Days for a canary of 1%, 10% or 50% to tell the old rate from the new: 2.2, 0.23 or 0.05 days for fallbacks, 52, 5.7 or 1.9 for declines, and 1,588, 179 or 71 for bad rentals](visuals/rollout-canary.json)

A small share is safe, and slow to learn from. The count of [how many renters](wiki:offline-and-online-evaluation#how-many-renters) gives the days: a 5% risk and 80% power, with a share of the 10,400 requests a day.

- **Fallbacks, from 1 in 100 to 5**: 2.2 days at 1%, as the gap is large.
- **Declines, from 3.8 in 100 to 4.6**: 52 days at 1%, 5.7 at 10%, 1.9 at 50%.
- **Bad rentals, from 1.0 in 1,000 to 0.8**: 71 days at 50%, and then 28 days for the claims.
- **At 1%** that takes 1,588 days, 4.4 years.
- **So** a 1% canary guards time, errors and big jumps in fallbacks. Whether the model is better is for large shares, offline weeks and claims.

> **More detail.**
>
> - The days are Z² × (p₁(1 − p₁) ÷ (1 − s) + p₂(1 − p₂) ÷ s) ÷ (R × δ²), with s the canary's share, R the counts a day and δ the gap between the rates. Z² is 7.85.
> - At 50% of 10,000 rentals a day, 71 days is the 353,000 rentals a group of [the test lesson](wiki:offline-and-online-evaluation#when-renters-affect-each-other).

## Going back

![A canary of 10% to v7 makes 54 in 100 of its requests fall back, so after 100 requests, 2.3 hours, the router sends all of them to v6 again, which still has its file, its limit and its features](visuals/rollout-back.json)

A step back needs the old version still there. A canary sends 10 in 100 requests to v7: 43 an hour. v7 is twice as slow, so 54 in 100 of its requests fall back ([serving models](wiki:model-serving#a-requests-50-ms)), and after 100 requests, 2.3 hours, the alarm fires.

- **The name moves**: `production` points to v6 again. A setting, not a new deploy.
- **What has to be kept**: the model file, the code of its features, its limit, and the weeks it learned from.
- **The limit**: on weeks 33 and 34, v6 with v7's limit declines 6.1 in 100 requests, and 4.3 with its own.
- **Features**: if v7 needed a new feature, the old path has to go on computing the old ones.

> **More detail.**
>
> - Assumed: 54 in 100 fall back, as in [the serving lesson](wiki:model-serving#when-the-model-is-late) where the model is twice as slow. 43 an hour is 10,400 × 10% ÷ 24.
> - A version nobody can run again is a deletion. Keep the last good one for as long as claims on the newest one are still to come.

## When to train again

![Bad rentals caught by a check never retrained, retrained every 8 weeks, on a signal and every week over 40 weeks, and the gaps between them in the same 30 samples](visuals/rollout-when.json)

Training costs time, and each version has to pass its checks. How often is a number to measure: 30 samples of 40 weeks in the same world, with the check trained never, every 8 weeks, on a signal, or every week.

- **The signal**: the first-week claims of the latest 2 weeks catch under 22 of 100 (the trigger, assumed), at least 4 weeks after the last training.
- **Never**: it catches 10.7 of 100 bad rentals in weeks 31 to 40, in the middle sample.
- **Any retraining wins**: in the same worlds every 8 weeks (3 trainings) beats never in 30 of 30 samples, by 4.1 points in the middle.
- **Each step adds less**: the signal (5 trainings) adds 0.8 over every 8 weeks, and every week (29) adds 1.5, each in 30 of 30.
- **When each training is costly**: the signal comes within 0.6 points of every week with 5 trainings instead of 29. Every week was ahead in 29 of 30.
- **Late claims**: even every week trains on weeks 4 to 11 old, and catches 16.3 against 18.1 for the best these two features can do.

> **More detail.**
>
> - A new model is fitted on the 8 newest weeks whose claims are final, and its limit set on the latest 2 weeks. With no change in the world the signal trained once in 2 of 30 samples.
> - A rule of thumb, not tested here: the calendar suits slow change, a signal sudden change.
> - The [case studies](wiki:ml-case-studies) put this topic to work, design by design.

## A model that learns from what it showed

![The search ranking learns from the drills it showed: with no random answers it stays at 220 bookings per 1,000 searches against 290 for the best three, with 5 in 100 random it reaches 286](visuals/rollout-loop.json)

A model trained on its own logs sees only what it showed. A good option it never showed has no rate in the logs, and a ranking that shows what its logs rate best does not show it at the next training either.

- **Borrowbench's search ranking**: 12 drills near a renter, each with a chance of being booked when shown (assumed). The old ranking showed 6.
- **Greedy**: it learns each day from its logs and shows the 3 drills with the best rate. It stays at 220 bookings per 1,000 searches.
- **What it misses**: drills 7 and 8, booked 8 and 12 in 100 when shown, were never shown. With them the best 3 would give 290.
- **Random answers**: 5 searches in 100 get 3 drills at random, marked as random in the log. Drill 8 shows on day 3, and day 40 gives 286.
- **What it costs**: those searches book 190 per 1,000, not 290: about 5 bookings per 1,000 searches.

> **More detail.**
>
> - Over 100 samples the greedy ranking never shows drill 8. With random answers it shows by day 2 to 10 every time, and day 40 gives 285 on average against 220.
> - The rental check has the same gap: it learns only from the rentals it approved ([outcomes only for what was approved](wiki:training-data-and-labels#outcomes-only-for-what-was-approved)).
> - The log marks the random answers, so that a later test can use them as a fair sample. [Video recommendations](wiki:design-recommendations#what-it-chose-to-show) does the same.
