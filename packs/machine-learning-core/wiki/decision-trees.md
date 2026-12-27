+++
title = "Decision trees"
topics = ["Classical models"]
order = 3
+++

![A tree grown from 40 Potlark subscribers: a new subscriber, 1 week away with 2.0 stars, answers three questions and reaches a leaf where 5 of 9 cancelled](visuals/tree-walk.json)

A **decision tree** answers by asking about one column at a time. [Potlark](wiki:classical-models#the-company-in-these-lessons) grew this one from 40 subscribers, to say who cancels within four weeks. A new subscriber walks down it: 1 week away, 2.0 stars.

- **A question**: one column and a cut, such as "weeks since the last box, 2 or fewer?". Yes goes one way, no the other.
- **A leaf**: where the questions end. It answers with what most of its training subscribers did: 5 of the 9 here cancelled, so it says cancels for the new one.
- **The 40 are picked for the lesson**: 15 of them cancelled, not 1 in 10 as at Potlark, so that the tree has cancels to learn from.

> **More detail.**
>
> - A leaf can give its share, 5 of 9, as a chance. A chance from 9 subscribers is a thin one. Turning a chance into an answer takes a [threshold](wiki:classification-metrics#moving-the-threshold).
> - Here the tree sees two columns, weeks since the last box and average stars. Each subscriber's late boxes and weeks subscribed are left out of this lesson's 40.

## Choosing the first question

![All 32 cuts of the 40 subscribers tried one by one: weeks ≤ 1 leaves a mean Gini of 0.402, stars ≤ 2.3 of 0.427, and weeks ≤ 2 of 0.242, the lowest](visuals/tree-gini.json)

The tree tries every cut of every column, and keeps the one that leaves its two sides least mixed. The **Gini** of a set measures how mixed it is.

$$
\text{Gini} = 2p(1 - p)
$$

Here p is the share of the set's subscribers who cancelled: Gini is 0 when all did or none did, and 0.5 when half did. A cut's mean Gini counts each side by its size.

- **All 40**: p = 15/40, so the Gini is 0.469.
- **`weeks ≤ 2`**: 31 subscribers say yes, 6 of them cancelled, and 9 say no, all 9 cancelled. Mean Gini 0.242, the lowest of the 32 cuts.
- **Greedy**: it takes the best cut for this question, then asks the same of each side. It never looks ahead.

> **More detail.**
>
> - **Entropy**, −p log₂ p − (1 − p) log₂(1 − p), is the other usual measure. It is 0 for a pure set too and 1 for half and half, on another scale. Here both cut first at `weeks ≤ 2`; on 1,000 other samples of 40 they cut first at the same place 865 times.
> - scikit-learn's trees use Gini by default.

## Questions are cuts of the plane

![The cuts of the tree drawn on the two columns, with a box for each leaf: 15 subscribers wrong with no question, 6 with one, 6 with two and 5 with three](visuals/tree-boxes.json)

Each question cuts the plane of the columns in two, along one axis. A tree is a set of boxes, and each box has the answer most of its subscribers gave.

- **No question**: one box, which says stays: the 15 who cancelled are wrong.
- **`weeks ≤ 2`**: 9 subscribers on one side, all of whom cancelled. 6 cancels are still in the other box.
- **Two questions**: the box with 31 splits into 13 and 18, and the 18 are pure. Still 6 wrong, both parts answer stays.
- **Three questions**: the box of 13 splits into 4 and 9, and the 9, 5 of whom cancelled, now says cancels. 5 wrong. All these counts are on the 40 the tree was grown from.

> **More detail.**
>
> - A cut can leave the number of wrong answers where it was and still help: the second question made one box pure (Gini 0), and a later question can use that.
> - The boxes' edges run along the axes. A boundary at an angle takes a staircase of them.

## A tree grown to the end

![A tree grown until every leaf is pure: 10 leaves for 40 subscribers, none wrong on the 40, 533 wrong of 2,000 new subscribers where the depth-3 tree gets 546 wrong](visuals/tree-grown.json)

Left alone, a tree keeps asking until each leaf holds only cancels or only stays. This one has 10 leaves, 3 of them with a single subscriber, and no wrong answer on its own 40. A tree has at most one leaf for each subscriber.

- **On the 40**: 0 wrong, against 5 for the tree of depth 3.
- **On 2,000 other subscribers** (677 cancel, 1 in 3, not Potlark's 1 in 10): 533 wrong for the full tree, 546 for depth 3. This sample is lucky for the full tree.
- **On 301 other samples of 40**, scored on the same 2,000: the full tree is wrong on 562 at the median, depth 3 on 500, and the full tree is the worse in 233 of 301. Do not stop at one sample.
- **[Overfitting](wiki:overfitting)**: the small leaves fit the chance of these 40 subscribers, not the rule behind them.

> **More detail.**
>
> - Nothing was chosen on the 2,000. Depth 3 was set before looking at them.
> - With more subscribers a full tree still overfits, but there is more for each leaf to learn from.

## How deep, and how small a leaf

![The share wrong against the depth of a tree on 3,000 training and 3,000 validation subscribers: training falls to 5.6%, validation is lowest at depth 3 with 18.7%](visuals/tree-depth.json)

**Depth**, the **smallest leaf** and **pruning** hold a tree back. Training error always prefers the bigger tree, so each is chosen on a validation set, and a [test set](wiki:data-splits-and-leakage#the-test-set-used-again-and-again) is used once at the end.

- **The 3,000s**: 3,000 to train, 3,000 to validate and 3,000 to test; about 1 in 3 cancel, as in the 2,000, not Potlark's 1 in 10.
- **Depth**: validation is lowest at depth 3, 18.7%. Training keeps falling, to 5.6% at depth 14.
- **Smallest leaf** of 50 subscribers: validation stays at 19.2% from depth 6 on, as no cut may leave a leaf smaller than that.
- **Test**: depth 3 gets 20.4% wrong on 3,000 other subscribers, above the 18.7% it was picked for. Over 100 other draws the test error was on average 0.3 points above the validation error, and about 0.9 points either way: most of this gap is luck. Always saying stays is wrong 33%.
- **Pruning**: grow a big tree, then cut back the branches that don't pay for their leaves.

> **More detail.**
>
> - On those 100 draws of the three sets, validation picked a depth of 3 in 20, 4 in 52, 5 in 23, and 6 or 7 in 5. The test error was the higher in 62 of the 100.
> - scikit-learn names them `max_depth`, `min_samples_leaf` and `ccp_alpha`.

## A few rows, another tree

![Two trees of two questions each, from the 40 subscribers and from the same 40 with 4 swapped for others: the first question moves from weeks ≤ 2 to weeks ≤ 4](visuals/tree-unstable.json)

A tree is **unstable**: a small change in its data can move a cut, and every question below it. Averaging many trees, [the next lesson's forest](wiki:random-forests), calms that.

- **Swap 4 of the 40** subscribers for 4 others, 1,000 times: the first question changed in 82 of them, and some cut in 684, even if only from 2.1 to 2.2.
- **Answers move less**: some answer changed for 475 of the 1,000 swaps, and for 6.3% of 2,000 others on average.
- **Shown**: the first of those 82, where `weeks ≤ 2` became `weeks ≤ 4`.
- **Why**: a cut is chosen from a handful of subscribers near it, so another handful can tip a close choice.

> **More detail.**
>
> - A tree is also a model of a set of rows, not of a smooth rule: its answer jumps at each cut.
> - A change of a few rows moving the whole tree is why a single tree is rarely the model that ships.

## What trees are good at

![The tree of 40 as four rules, one for each leaf, beside the same questions asked in days and hundredths of a star](visuals/tree-rules.json)

A tree reads as rules, and it needs no scaling. A cut compares one column's values with each other, so only their order counts.

- **A path you can read**: "weeks ≤ 2 and 1.5 < stars ≤ 2.1: 5 of 9 cancelled" is one leaf. A subscriber's answer comes with its reason.
- **No [scaling](wiki:features#which-models-need-scaling)**: with weeks counted in days and stars in hundredths, the tree asks the same questions and answers the same for all 40, and for 2,000 others.
- **Names and numbers**: a question can be about a number (stars) or a name (is the box Quick?), and how a library takes names differs.
- **Not good at**: a boundary at an angle, which takes a staircase of boxes. A tree extends no trend: beyond the values it saw it repeats its last leaf's answer.

> **More detail.**
>
> - A tree that sorts subscribers by stars would sort them the same by their rank. That is why a log or a unit change leaves it alone.
> - A new subscriber with 12 weeks away falls in the same leaf as one with 8: no line is extended beyond the data.
