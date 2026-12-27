+++
title = "Offline tests and A/B tests"
topics = ["ML in production"]
order = 2
+++

![A new search ranking has the booked tool in its top 5 on 42% of last month's searches against 38%, and then books 9.6% of renters against 10.0% in an A/B test](visuals/abtest-offline-online.json)

An **offline test** measures a model on past data. An **A/B test** gives it to some users and measures what they do. [Borrowbench](wiki:ml-in-production#the-tool-rental-in-these-lessons)'s new search ranking won the first and lost the second.

- **Offline**: fast, safe and repeatable, but the past shows only what the old ranking showed, and what renters did then.
- **Online**: what renters really do now. Slower, and a worse model reaches real renters.
- **Both, in order**: offline to choose what is worth testing, online to decide.

> **More detail.**
>
> - Last month's logs say which tool a renter booked, not whether it would be free on the day another renter asks. Popular tools score well there and are often out already.
> - Logs of the old ranking [favour models like it](wiki:retraining-and-rollout#a-model-that-learns-from-what-it-showed): renters could only book tools they were shown.

## Three kinds of measure

![The model's measure, top-5 hit rate offline; the product's, booking rate in the test; and three guardrails: bad rentals, owners' cancellations and search time](visuals/abtest-metrics.json)

Decide before the test what decides it. The model's measure picks what to test, one product measure decides, and **guardrails** are the measures that must not get worse.

- **The model's measure**: top-5 hit rate, on last month's searches that ended in a booking.
- **The product's measure**: the booking rate, the share of renters who search and then book.
- **Guardrails**: bad rentals, bookings owners cancel, and how fast search answers.
- **One measure decides**: of 20 independent measures that don't really change, one or more will move by chance 64 times in 100.

> **More detail.**
>
> - The 64: each has a 5% chance of moving by chance, so all 20 stay still 0.95²⁰ = 36% of the time.
> - Bad rentals are known only weeks later ([labels come late](wiki:training-data-and-labels#labels-that-come-late)), so that guardrail is read 4 weeks after the test.
> - Check the split itself: with 500,000 renters, 50 in 100 to each side, a group more than about 1,200 off 250,000 means a broken split, not a result.

## Split at random

![The gap in booking rate, B minus A, as renters come in: −0.19 at 10,000 a group, then +0.46 ± 0.34 at 60,000, and +0.47 ± 0.17 after a week](visuals/abtest-split.json)

A coin toss puts each renter in A or B, so on average the groups differ only in the ranking they see. The gap in booking rate comes with a range, which narrows as renters come in.

$$
\text{gap} ± 1.96 \sqrt{\frac{p_A(1 - p_A)}{n_A} + \frac{p_B(1 - p_B)}{n_B}}
$$

Here p_A and p_B are the two groups' booking rates, n_A and n_B their renters, and the root is how much the gap varies from test to test.

- **The coin**: in practice a hash of the renter's id, so a renter sees the same ranking on every visit.
- **After a week**: +0.47 ± 0.17 points, 250,000 renters a group.
- **A 95% interval** comes from a rule that, used on many tests, gives ranges that hold the true gap 95 times in 100. It doesn't make this range 95% likely to.
- **The p-value**: if B changed nothing, how often a gap at least this large would come by chance. Here far below 0.05.

> **More detail.**
>
> - The range narrows with the square root of the renters: 25 times as many, a fifth as wide, from ± 0.84 to ± 0.17.
> - Early numbers swing: B was −0.19 points at 10,000 a group. The rates in the picture are assumed and the renters drawn with a fixed seed.
> - The formula counts each renter once. A measure per rental, such as bad rentals, needs a wider range, as the rentals of one renter are alike.
> - Before the real test, an **A/A test**, both groups on the old ranking, checks the split and the counting.

## How many renters

![Renters needed in each group against the rise to find: 14,700 for +1 point, 57,800 for +0.5 and 228,600 for +0.25, beside a week's 250,000](visuals/abtest-sample-size.json)

Decide the smallest rise worth finding before the test starts. Half the rise needs four times the renters, so that rise sets how long the test runs.

$$
n = \frac{7.85 \left( p_A(1 - p_A) + p_B(1 - p_B) \right)}{δ^2}
$$

Here n is the renters in each group, δ the rise to find (0.005 for half a point), and 7.85 is (1.96 + 0.8416)², for a 5% risk and finding it 4 times in 5.

- **+1 point**: 14,700 renters a group. **+0.5**: 57,800.
- **+0.25**: 228,600, which a week of renters covers, 250,000 a group.
- **+0.1**: 1.4 million a group, more renters than search in five weeks.
- **Power**: 80% finds a real rise of that size 4 times in 5. 90% needs a third more: 306,000 for +0.25.

> **More detail.**
>
> - 1.96 leaves 2.5% of chance gaps on each side: a 5% risk of a false winner or loser. And 80% of a normal curve lies below 0.84 spreads above its middle.
> - A test is planned in whole weeks, as Saturday's renters are not Tuesday's. Many renters come back, so a second week adds fewer than 500,000 new ones.

## Looking too often

![20 A/A tests, looked at after every 10,000 renters a group: stopped at the first look outside the range, 5 of 20 find a gap, against 1 of 20 looked at once at the end](visuals/abtest-peeking.json)

The 5% risk holds for one look at the planned end. Stop a test at the first look that seems to win, and about one test in four finds a gap that isn't there.

- **An A/A test**: both groups the same, so every gap found is a false one.
- **One look, at the end**: 1 of these 20 outside the range, and 5% of 10,000 such tests.
- **25 looks, stop at the first outside**: 5 of these 20, and 27% of 10,000 tests.
- **Instead**: fix the length and decide once, or use a test made for many looks.

> **More detail.**
>
> - The looks of one test overlap, so 25 of them give 27%, not the 1 − 0.95²⁵ = 72% of 25 separate tests.
> - **Sequential tests** widen the range at the early looks, so that the risk over all of them stays at 5%.
> - Watching a guardrail every day, to stop a test that harms renters, is fine. Stopping for harm declares no winner.

## When renters affect each other

![Three cases: a ranking where both groups share the same tools, the rental check which would need 14 weeks, and new terms that must reach everyone](visuals/abtest-interference.json)

A test assumes that one renter's group doesn't change what another gets. On Borrowbench both groups book from the same tools, and some changes can't wait for a test, or can't be split.

- **Shared tools**: if B's renters book the free drills first, A's find fewer. The gap can be larger than a launch to all would give.
- **Split by city**: whole cities go to A or B, or a city switches every hour. Fewer units, so a wider range.
- **Too slow**: to see bad rentals fall from 1.0 to 0.8 in 1,000, the rental check needs 353,000 rentals a group, then 4 weeks of claims: 14 weeks.
- **Everyone at once**: new terms. Compare before and after, knowing the season changes too.

> **More detail.**
>
> - The 353,000 is for a 5% risk and 80% power, as above.
> - A **holdout** keeps a small share of requests on the old rental check for months. It costs little if the new one is better, and it takes longer still, as its group is small.
> - Replaying old requests through a new check says which it would decline, but outcomes exist only for those the old check approved ([outcomes only for what was approved](wiki:training-data-and-labels#outcomes-only-for-what-was-approved)).

## Better on average, worse for some

![The week's test by slice: +0.47 for all renters, +0.79 for returning renters and −0.79 ± 0.29 for new renters](visuals/abtest-slices.json)

An average can hide a group that loses. Look at the slices you named before the test, each with its own range, which is wider as the slice is smaller.

- **All renters**: +0.47 ± 0.17 points.
- **Returning renters**: +0.79 ± 0.20, 200,000 a group.
- **New renters**: −0.79 ± 0.29, 50,000 a group. A fifth of renters book less.
- **Named in advance**: of 20 slices looked at afterwards, one may differ by chance alone.

> **More detail.**
>
> - The average is the slices weighted by their renters: 0.8 × 0.79 + 0.2 × (−0.79) = 0.47.
> - What to do with it is a product choice: fix the ranking for renters with no history, or ship it to returning renters only.
> - Shipping in steps, and rolling back, is [a later lesson](wiki:retraining-and-rollout#shadow-then-1-then-all) of this section.
