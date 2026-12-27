+++
title = "Retraining and rollout"
topics = ["ML in production"]
order = 6
+++

![Two versions of the rental check: v6 fitted on weeks 1 to 8 and v7 on weeks 23 to 28, with the code, data, limit and what each caught, and the four things to keep to go back to a version](visuals/rollout-version.json)

[Monitoring](wiki:monitoring-and-drift) says the rental check got worse. The answer is a new model, and a new model is a change to a live system, so it goes out in steps and can come back.

- **A version** is a name for everything that made the answers: the code, the data weeks it learned from, the settings, and its **limit**, the score above which it declines (1 request in 26 here).
- **v6** is the check of weeks 1 to 8. **v7** is fitted on weeks 23 to 28, after the change began in week 15.
- **On weeks 29 and 30**, which neither has seen and whose claims are all in, v6 catches 11 of 100 bad rentals and v7 16. Over 20 samples v7 was ahead each time: 11 (8 to 15) against 15.5 (12 to 21).
- **Two limits**: −1.4 for v6 and −1.7 for v7. A limit goes with its model, as the section on going back shows.

> **More detail.**
>
> - It is a sample, as in the monitoring lesson: 4,000 rentals a week, about 1 in 20 of them bad. The two versions are fitted and scored in a world that changes from week 15.
> - The limit is set on the latest requests, with no label: it declines the 1 request in 26 the model likes least.
> - MLflow's Model Registry keeps numbered versions with the run that made each, and aliases such as `champion` that can point to another version.

## Checks before anyone sees it

![v6 and v7 on the same rentals: caught 11 and 16 of 100 bad, garden tools 12 and 40, other tools 10 and 7, declined 4.3 and 3.8, and the rule each has to pass](visuals/rollout-checks.json)

A new version passes checks that were written before it was trained. They cost nothing in front of a renter.

- **Caught**: 16 of 100 bad rentals against 11, on weeks 29 and 30.
- **By slice**: garden tools of €250 or more, 12 caught and 40 (107 bad rentals). Other tools, 10 and 7 (318). The same slices were named before.
- **Declined**: 4.3 in 100 of the requests of weeks 33 and 34 for v6 and 3.8 for v7, against 1 in 26 (3.85).
- **Time and features**: the time of a request on a copy, and the features of 1,000 past requests replayed, each equal to what the old path gives. Both rows are assumed.
- **The rule**: other tools lose 3, which is under the 5 the rule allows. Counted on the same bad rentals, the difference is −3.1 ± 2.3, and the range reaches −5.4. So the rule is a decision, made before the run, not a result.

> **More detail.**
>
> - On the other tools, 12 bad rentals were declined only by v6 and 2 only by v7. The ± is 1.96 × √(12 + 2) ÷ 318, in points.
> - The slice rule is the one of [better on average, worse for some](wiki:offline-and-online-evaluation#better-on-average-worse-for-some).

## Shadow, then 1%, then all

![v7 first answers every request without deciding any, and then decides for 1%, 10%, 50% and all of them, while v6 stays stored](visuals/rollout-stages.json)

A new version meets the real requests in steps, each wider than the last, and each can stop.

- **Shadow**: v7 answers every request, its answers are logged, and nobody sees them. In week 34 it differs from v6 on 134 of 4,000 requests.
- **What shadow cannot say**: of those 134, v7 would decline 59 that v6 approved. The rentals happened, so they have labels. The other 75 v6 declined and v7 would approve: no rental, no label. What those renters would have done is not in any log.
- **1%**: v7 decides for 104 requests a day. Errors, fallbacks and time show in hours.
- **10%, 50%, all**: 1,040 requests a day, then half, then every request. v6 stays stored while claims are still to come.

> **More detail.**
>
> - Over 20 samples the two differ on 3.0 of 100 requests (2.0 to 3.8).
> - KServe's canary rollout puts a share of the traffic on the new revision, and removing the canary sends it all back.

## What a small share can see

![Days for a canary of 1%, 10% or 50% to tell the old rate from the new: 2.2, 0.23 or 0.05 days for fallbacks, 52, 5.7 or 1.9 for declines, and 1,588, 179 or 71 for bad rentals](visuals/rollout-canary.json)

A small share is safe, and it is slow to learn from. The count of [how many renters](wiki:offline-and-online-evaluation#how-many-renters) gives the days: a 5% risk and 80% power, with a share of the 10,400 requests a day.

- **Fallbacks, 5 in 100 against 1 in 100**: 2.2 days at 1%, as the gap is large.
- **Declines, 4.6 in 100 against 3.8**: 52 days at 1%, 5.7 at 10% and 1.9 at 50%.
- **Bad rentals, 0.8 in 1,000 against 1.0**: 1,588 days at 1%, which is 4.4 years. At 10%: 179. At 50%: 71, and then 28 days for the claims.
- **So** a 1% canary guards time, errors and fallbacks. Whether the model is better is for the big shares, or for the offline weeks, and for the claims.

> **More detail.**
>
> - The days are Z² × (p₁(1 − p₁) ÷ (1 − s) + p₂(1 − p₂) ÷ s) ÷ (R × δ²), with s the canary's share, R the counts a day and δ the gap between the rates. Z² is 7.85.
> - At 50% of 10,000 rentals a day, 71 days is the 353,000 rentals a group of the test lesson.

## Going back

![A canary of 10% to v7 makes 54 in 100 of its requests fall back, so after 100 requests, 2.3 hours, the router sends all of them to v6 again, which still has its file, its limit and its features](visuals/rollout-back.json)

A step back needs the old version still there. A canary sends 10 in 100 requests to v7: 43 an hour. v7 is twice as slow, so 54 in 100 of its requests fall back ([serving models](wiki:model-serving#a-requests-50-ms)), and after 100 requests, 2.3 hours, the alarm fires.

- **The name moves**: `production` points to v6 again. A setting, not a new deploy.
- **What has to be kept**: the model file, the code of its features, its limit, and the weeks it learned from.
- **The limit**: v6 with v7's limit declines 6.1 in 100 requests, not 4.3.
- **Features**: if v7 needed a new feature, the old path has to go on computing the old ones.

> **More detail.**
>
> - Assumed: 54 in 100 fall back, as in the serving lesson where the model is twice as slow. 43 an hour is 10,400 × 10% ÷ 24.
> - A version nobody can run again is a deletion. Keep the last good one for as long as claims on the newest one are still to come.

## When to train again

![Bad rentals caught by a check never retrained, retrained every 8 weeks, when claims fall and every week, over 40 weeks: 10.7, 14.8, 15.8 and 16.5 in the last 10 weeks, against 18.1 for the best of these two features](visuals/rollout-when.json)

Training costs time and each new version has to be checked. The question is how often, and the answer is a number to measure.

- **Never**: 16.5 of 100 caught over weeks 15 to 40 and 10.7 in weeks 31 to 40, in the middle of 30 samples.
- **Every 8 weeks**: 3 trainings, 18.6 and 14.8. **When claims fall**: first-week claims of the last 2 weeks under 22 of 100 (assumed), 5 trainings, 19.0 and 15.8. **Every week**: 29 trainings, 19.3 and 16.5.
- **The gap that is clear**: 9.2 to 12.9 for never in weeks 31 to 40, against 13.5 and over for the others. The three that retrain overlap.
- **The best these two features can do**: 18.1, fitted and scored on weeks that all follow the new relation. A weekly model uses weeks 4 to 11 old, because claims come late.
- **Which fits**: the calendar when change is slow, a signal when it is sudden, every week when labels come fast.

> **More detail.**
>
> - A new model is fitted on the 8 newest weeks whose claims are final, and its limit set on the latest 2 weeks. Whether a version is better is the check of the first section.
> - In 30 runs with no change the signal trained once in 2 of them.

## A model that learns from what it showed

![The search ranking learns from the drills it showed: with no random answers it stays at 220 bookings of 1,000 searches against 290 for the best three, with 5 in 100 random it reaches 286](visuals/rollout-loop.json)

A model trained on its own logs sees only what it showed. If a good option was never shown, it has no rate, and the next training does not show it either.

- **Borrowbench's search ranking**: 12 drills near a renter, each with a chance of being booked when shown (assumed). The old ranking showed 6 of them.
- **Greedy**: the ranking learns each day from its logs and shows the best 3 it has seen. 220 bookings of 1,000 searches on day 40. Drill 8, booked 12 in 100, is never shown, and the best 3 would give 290.
- **Random answers**: 5 searches in 100 get 3 drills at random, and the log marks them as random. Drill 8 shows on day 3, and day 40 gives 286.
- **Over 100 samples**: the greedy ranking never shows drill 8. With random answers it shows by day 2 to 10 (day 2 in the middle) every time, and day 40 gives 285 on average against 220.
- **What it costs**: 5 in 100 searches show a worse choice: about 4 bookings of 1,000.

> **More detail.**
>
> - The same holds for the rental check: it learns only from the rentals it approved. The 1 in 10 of the declined requests approved at random is the same idea ([outcomes only for what was approved](wiki:training-data-and-labels#outcomes-only-for-what-was-approved)).
> - The log marks which answers were random, so that a later training or test can use them as a fair sample.
