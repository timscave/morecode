+++
title = "Training data and labels"
topics = ["ML in production"]
order = 1
+++

![Four sources of labels at Borrowbench: the claims team, what renters booked, a rule for tools not returned, and a photo model, each with its catch](visuals/labels-sources.json)

A **label** is the answer a model learns to give. For [Borrowbench](wiki:ml-in-production#the-tool-rental-in-these-lessons)'s rental check it is whether a rental went bad. A course hands you the labels. At work you find them, and each source is wrong in its own way.

- **People**: the claims team rules on what owners report. Often the most careful source, and the slowest.
- **What users did**: a booking, a click, a return on time. Free and plentiful, and [logged as events](wiki:design-clickstream).
- **A rule**: "not back 14 days after its end date" labels a rental bad with no person looking.
- **Another model**: a photo model's answer, used as a label for something else.

> **More detail.**
>
> - Rules that are each often wrong can be combined. In **weak supervision** people write many such rules, and a model weighs them by how often they agree into one label per example. Snorkel is a library that does this.
> - The label has to be the thing the business cares about. "The owner claimed" and "the claims team upheld the claim" are two labels with different counts: 50 and 10 a day.

## Two people, one claim

![Ana and Ben label the same 200 claims: they agree on 170, chance alone gives 65%, kappa is 0.57, and after a rule for scratches 0.85](visuals/labels-agree.json)

When people label, they don't always agree, and that noise limits what a model can learn and how well you can measure it. Give the same examples to two people, measure their agreement beyond chance, and read the cases they split on.

$$
κ = \frac{p_o - p_e}{1 - p_e}
$$

Here p_o is the share of claims the two agree on (0.85), and p_e the share they would agree on by chance, each guessing at their own rate (0.65).

- **Agreement**: 170 of 200 claims, 85%. It sounds high, but most claims are rejects, so chance alone agrees often.
- **Chance**: Ana upholds 50 of 200, Ben 40. Guessing at those rates, they would agree 65% of the time.
- **Kappa**: 0.57 before the rule. 1 is full agreement, and 0 is no better than chance.
- **The guide**: a rule for the cases they split on, "scratched is wear", and kappa is 0.85 on 200 new claims.

> **More detail.**
>
> - The chance part: both uphold with 0.25 × 0.20 = 0.05, both reject with 0.75 × 0.80 = 0.60, together 0.65.
> - Where two people still disagree, a third can settle it, or the example can keep both labels as a chance.
> - Keep labelling a small share twice once the guide is fixed. New kinds of claims bring new splits.

## Labels that come late

![Bad rentals known by week of return: 70 a week until week 9, then 63, 49 and 28 as claims are still to come; 3 weeks later all are 70](visuals/labels-late.json)

A bad rental is known only when its owner claims, up to 4 weeks after the return. Until then the newest rentals look good, and a model trained on them learns that recent renters are safer than they are.

- **Today**, the end of week 13: week 12 shows 28 of its 70 bad rentals. Weeks 10 to 12 miss 70 between them.
- **No claim yet is not a good rental**: it is a label still to come.
- **Train on final labels**: only weeks whose claims are all in, 1 to 9 today.
- **The cost**: the newest rentals the model learns from are about a month old.

> **More detail.**
>
> - The 70, 4 in 10 and other numbers are assumed. To find the real wait, count how long claims took to arrive in past months.
> - Card payments are the same: a chargeback can come weeks after the payment, so [fraud labels](wiki:design-fraud-detection#labels-that-come-weeks-later) mature late too.
> - To compare a new week with an old one, compare both at the same age: week 12 after one week against week 8 after one week.

## Outcomes only for what was approved

![New renters by tool value: the check declines those over €400, a line fitted to the approved ones says 5 in 1,000 at €950, and approving some at random shows 12](visuals/labels-accepted.json)

The model that decides who may rent also decides which outcomes are ever seen. Trained only on approved rentals, the next model knows nothing about the requests the last one declined.

- **Declined**: new renters asking for a tool worth over €400. No rental, so no label.
- **Carried on**: a line through the approved bands says about 5 bad rentals in 1,000 at €950.
- **Explored**: 1 in 10 of those requests approved at random, with a deposit, a year later: 12 in 1,000.
- **Weighted**: each explored rental stands for 10 declined ones, so it counts 10 times in training.

> **More detail.**
>
> - The rates of the circles are assumed, and the squares are drawn from them with a fixed seed: 2,000 rentals in each band. Over 200 such years the €950 band always came out above the line.
> - Exploring costs money: these renters go bad more often. A smaller share costs less and takes longer to learn from. A ranking has the same need: [a model that learns from what it showed](wiki:retraining-and-rollout#a-model-that-learns-from-what-it-showed).
> - Lending, insurance and [moderation](wiki:design-content-moderation#data-and-features) have the same gap: only what was let through is ever followed up.

## One in a thousand

![For a renter whose real risk is 1 in 100, weighting the bad rentals or keeping 1 good rental in 10 makes the model say 0.09; a threshold of 0.005 leaves it at 0.01](visuals/labels-rare.json)

With 1 bad rental in 1,000, a model that approves everyone is [right 99.9% of the time](wiki:classification-metrics#what-many-harmless-listings-change), and useless. Weights or sampling make the bad ones count more and change the chances. A threshold changes only the decision.

$$
p = \frac{q}{q + 10(1 - q)}
$$

Here q is what a model trained with each bad rental counted 10 times says (0.09), and p the real chance it stands for (0.01).

- **A weight of 10 on bad rentals**: the model says 0.09 for a renter whose rentals go bad 1 time in 100.
- **Keep 1 good rental in 10**: training is about 10 times smaller, and the model says 0.09 too.
- **A threshold**: train on all of them, keep the 0.01, and [decline from 0.005](wiki:classification-metrics#choosing-the-threshold-from-the-costs) instead of 0.5.
- **Correct it back** where the number is used as a chance: to price a deposit, or to count bad rentals to expect, as [fraud](wiki:design-fraud-detection#one-fraud-in-a-thousand) and [ad clicks](wiki:design-ad-click-prediction#a-chance-that-is-money) do.

> **More detail.**
>
> - The sums: 10 × 200 bad against 19,800 good gives 2,000 / 21,800 = 0.092. Keeping about 1,980 of the 19,800 good gives 200 / 2,180 = 0.09.
> - Weights and sampling help a model that sees too few bad rentals to learn their shape. With enough of them, a threshold alone may do.
> - In scikit-learn, `LogisticRegression(class_weight={1: 10})` counts each example of class 1 ten times.

## Which examples to label next

![Of 10,000 return photos, 500 picked at random hold 29 damaged ones, the 500 the photo model is surest of none, and the 500 it is least sure of 243](visuals/labels-next.json)

People can label only so many examples. Those where the model is least sure often teach it most, and a share picked at random keeps a measure that is fair.

- **At random**: 29 damaged photos in 500. A fair sample, and mostly easy.
- **The surest**: 0 damaged in 500, all with a score near 0. The model already gets these right.
- **The least sure**: scores from 0.25 to 0.75, 243 damaged. The cases it gets wrong.
- **Mix the two**: most of the budget where it is unsure, and some at random to measure on.

> **More detail.**
>
> - Choosing what to label from the model's own doubts is **active learning**. Picking the least sure is its simplest form, **uncertainty sampling**.
> - The photos picked as unsure are not a fair test set, as they are the hard ones. Measure on the random ones.
> - The picture assumes the photo model's chances are [calibrated](wiki:classification-metrics#calibration): of photos it gives 0.5, half are damaged. Damage here includes wear, which is not a bad rental.
