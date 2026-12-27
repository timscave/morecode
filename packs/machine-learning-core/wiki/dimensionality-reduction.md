+++
title = "PCA and dimensionality reduction"
topics = ["Classical models"]
order = 8
+++

![24 subscribers by salads and bowls ordered a week, a line turned through them to find the direction along which their projections spread most, 0.64 at 37.5°, and the spread at a right angle, 0.05](visuals/pca-direction.json)

**Dimensionality reduction** swaps many columns for a few, keeping the differences. In a second table [Potlark](wiki:classical-models#the-company-in-these-lessons) has 50 numbers a subscriber: how often they ordered each of 50 dishes. **PCA** finds the directions of most spread.

$$
\text{spread}(u) = \frac{1}{n} \sum_{i=1}^{n} (x_i \cdot u)^2
$$

Here n is the number of subscribers, xᵢ one subscriber's row with each column's mean taken off, u a direction of length 1, and xᵢ · u the place of the subscriber along that direction.

- **The first direction** is the one with the largest spread (in orders a week, squared). In the picture, 0° (the salads axis) has 0.42, 90° has 0.27, and at 37.5° it is 0.64, the most of any angle.
- **The next one** is at a right angle to the first, with the most spread left: 0.05. The two add up to 0.69, as the 0.42 and 0.27 do.
- **The sign is arbitrary**: an arrow pointing the other way gives the same spread.
- **With many columns**, the same goes on: each direction is at a right angle to all the earlier ones, and has the most spread left.

> **More detail.**
>
> - PCA is principal component analysis. These 24 subscribers are made up, and both columns are orders a week, so they need no scaling. The next section is about when they do.
> - A direction is a weight for each column: here salads and bowls, with 37.5° meaning a bit more salads than bowls.

## Scale first

![The first direction of the same 24 subscribers with bowls counted in a week, in 12 weeks, and with each column divided by its spread](visuals/pca-scale.json)

PCA looks at spread, and spread depends on the unit. A column in larger numbers has more spread and takes the first direction.

- **Bowls a week**: the first direction is (0.79, 0.61), weights for salads and bowls.
- **Bowls in 12 weeks**, the same orders counted over more time: the spreads are 0.42 and 38.6, and the first direction is (0.09, 1.00): almost the bowls axis.
- **Each column divided by its spread**: both spreads are 1, and the first direction is (0.71, 0.71), in either unit.
- **So**: scale columns with the training rows' mean and spread before PCA, unless a column's spread itself means something, as these two orders a week do. In scikit-learn, `PCA` centers the columns but does not scale them, and divides by n − 1 (0.67, not 0.64, for the first spread here).

> **More detail.**
>
> - The scaling comes from the rows the directions are found on, and the same numbers are used for new subscribers.
> - Scaling treats every column as equally important, which is a choice too.

## How many directions

![The share of the variance kept by each of the first 6 directions of Potlark's 50 dish columns: 20.33%, 19.13%, 17.96%, 12.31%, 7.54% and 1.26%, with the 4th marked](visuals/pca-variance.json)

Each direction keeps a share of the total spread, the **variance**. They add up to 100% over all 50, in falling order. How many to keep is a choice.

- **The first 5** of the 50 directions keep 77.27% of the variance. The 6th keeps 1.26%, and none after it more. This is on 400 subscribers, with every column scaled.
- **Why 5 here**: the data are made up with 5 hidden tastes. A real table may show no clear drop.
- **Most variance is not most use**: the 4th direction keeps 12.31% but tells best who cancels. Its [area under the curve](wiki:classification-metrics#roc-and-precision-recall-curves) is 0.71 on 1,000 other subscribers, against 0.55 for the 1st (a direction's sign is ignored).
- **A rule for choosing**: a share of the variance, such as 80%, or the number that gives the best result on validation data.

> **More detail.**
>
> - In these made-up rows the chance to cancel depends on a taste for spicy dishes, which the 4th direction follows, and 101 of the 1,000 others cancelled: about Potlark's 1 in 10.
> - PCA never sees the label. A label can sit in a direction that varies little.

## Squeezing and rebuilding

![One subscriber's 50 dish counts, then the same counts rebuilt from 0, 1, 2, 5 and 10 numbers, with the error falling from 2.31 to 1.00 and 0.95 dishes over 1,000 others](visuals/pca-squeeze.json)

A subscriber's row can be reduced to its **scores**, the places along the first k directions, and rebuilt from them. The scores are the new columns.

$$
\hat{x} = \text{mean} + s_1 u_1 + s_2 u_2 + \dots + s_k u_k
$$

Here x̂ is the rebuilt row of 50 counts, mean the average row, u₁ to uₖ the first k directions, and s₁ to sₖ the subscriber's scores on them (with scaled columns, each rebuilt count is also multiplied by its column's spread).

- **Keep nothing**: every count is the average of its column. The error, the root of the mean squared miss, is 2.31 dishes over 1,000 others.
- **1 number** moves the counts together: 2.02, and for the subscriber shown, 1.19. **2 numbers**: 1.70.
- **5 numbers instead of 50**: 1.00. The made-up counts carry 1 dish of noise, so about 1.0 is near the floor.
- **10 numbers**: 0.95. The other 5 hold little but noise.

> **More detail.**
>
> - Keeping all 50 would rebuild every count exactly, noise included. Dropping directions drops detail.
> - The scores are numbers a model can take in place of the 50 columns, and the directions found on training rows are used for new ones.

## Maps of many columns

![60 subscribers in 3 groups of 50 columns shown by the first two directions, and by two t-SNE maps from different starts, with the gaps between groups and their widths](visuals/pca-tsne.json)

To look at many columns, **t-SNE** draws each row as a point in 2 numbers, so that rows that are near in the columns end up near on the map. It trusts the nearest ones, and does not keep the rest.

- **Not a fixed answer**: t-SNE starts at random and can end in another place, and it stretches gaps. In the columns the veggie–family gap is 1.3 times the quick–family gap; on 12 maps it was 1.8 to 2.1 times.
- **Widths shift too**: the quick cooks are 1.6 times as wide as the veggie fans in the columns, 1.4 to 1.8 times on those maps.
- **Read it for "which are near"**, not for how far apart groups are, or how big they are.
- **Perplexity** is roughly the number of neighbors it takes into account, and is a setting; 15 was used on these 60.

> **More detail.**
>
> - Each map ran 1,000 steps. The 12 starts (two are drawn) ended at costs, the KL divergence, from 0.30 to 0.38; keeping the lowest of several is allowed.
> - The picture's gaps run in the order veggie–quick, veggie–family, quick–family.
> - UMAP, a similar method, makes maps for the same use, and is read with the same care.

## What it gives and takes

![What 5 directions of the 50 columns give: 5 numbers instead of 50, less noise, and a picture, and what they take away: the dish names, the label, and some detail](visuals/pca-uses.json)

Fewer columns are not free. On 1,000 subscribers the directions were not found on:

- **Speed**: a model on the 5 scores compares 5 numbers per stored subscriber instead of 50, 10 times fewer; scoring a new subscriber costs 5 × 50 products once.
- **Less noise**: the rebuilt counts are 0.40 from the counts without the noise, the made-up counts being 1.05 from them.
- **A picture**: 2 scores can be plotted.
- **Names are lost**: each direction has a weight for all 50 dishes, none above 0.34 in the first 5, so a direction is not one dish.
- **A label can be lost**: the 4th direction keeps 12.31% of the variance and has the area under the curve 0.71. Keeping the first few by variance drops a label that sits in a later direction.
- **Use it with a check**: compare the model on the scores to the model on all columns, on validation data.

> **More detail.**
>
> - For a model that is fitted on training rows, the scaling and the directions also come from them alone, as with any [feature](wiki:features) step: otherwise the test rows leak into them (see [data splits and leakage](wiki:data-splits-and-leakage)).
> - Neighbors can be run on a few scores in place of many columns, where [distances get alike](wiki:neighbors-and-svms#many-columns).
