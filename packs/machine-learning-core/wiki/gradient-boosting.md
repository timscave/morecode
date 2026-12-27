+++
title = "Gradient boosting"
topics = ["Classical models"]
order = 5
+++

![24 subscribers by average stars and the boxes they took in four weeks: a first guess of 2.5 for all, a small tree fitted to its gaps, added by half, and the squared error falling from 1.833 to 0.842, 0.530 and 0.289 in three rounds](visuals/boost-rounds.json)

**Gradient boosting** builds a model one small tree at a time. It starts from one guess for everybody, and each tree is fitted to the gaps the trees before it leave. [Potlark](wiki:classical-models#the-company-in-these-lessons) predicts the boxes a subscriber takes in four weeks.

$$
ŷ_k = ŷ_{k-1} + η\, t_k(x)
$$

Here ŷₖ is the prediction after k trees, η the learning rate (0.5 here), x the subscriber's features, and tₖ(x) the answer of tree k, fitted to the gaps y − ŷₖ₋₁ that the first k − 1 trees leave.

- **Round 0**: the mean, 2.5 boxes, and a mean squared error of 1.833 on these 24 subscribers (boxes squared).
- **Each round**: a tree of 4 leaves is fitted to the gaps, and half of it is added.
- **After 3 rounds**: 0.842, 0.530 and 0.289, all measured on the 24 the trees were fitted to. More than half of the last fall is one subscriber, 1.8 stars with 4 boxes, a noisy point the third tree fits: a first look at overfitting.
- **Why "gradient"**: for half the squared error, ½(y − ŷ)², the gap is the negative slope of the loss. For another loss the tree is fitted to its negative slope, which is no longer the gap.

> **More detail.**
>
> - For the loss ½(y − ŷ)², the slope in ŷ is −(y − ŷ), so fitting a tree to the gaps is a step down the slope. With log loss and ŷ a score, the slope is the chance minus the label, not a gap in the score.
> - The trees are small (here 4 leaves). A deep tree would fit the gaps at once, noise included.

## Side by side, or one after the other

![For one subscriber, a forest's trees say 1.16, 1.11 and 1.34 boxes and the mean of 100 is 1.31, while boosting starts at 2.53 and adds −0.49, −0.49 and −0.38 for 1.17](visuals/boost-vs-forest.json)

A forest grows its trees side by side, each on its own draw, and averages them. Boosting grows them one after the other, each aimed at what the sum so far still gets wrong. A forest cuts variance; boosting cuts the error step by step, and can overfit.

- **Forest**: three of its trees say 1.16, 1.11 and 1.34 boxes for a subscriber 6 weeks away with 2.0 stars and 1 late box. The mean of 100 is 1.31.
- **Boosting**: starts at the mean, 2.53, and three trees add −0.49, −0.49 and −0.38 (half of each): 1.17.
- **One subscriber says little**: the made-up rule's mean for them is 1.05. Over 30 other training sets of 150, three rounds of boosting were 0.40 off on average and the forest 0.27, boosting further in 22 of the 30.
- **Order**: boosting's trees cannot be grown at once, as each needs the one before.

> **More detail.**
>
> - A forest's trees are usually deep and alike in quality; boosting's are small and each adds a little. Both are made of the same trees.
> - Neither number is the truth: the 1.31 and the 1.17 come from one training set of 150.

## Learning rate and number of trees

![Validation error against the number of trees for three learning rates: 0.5 is lowest at 3 trees, 0.1 at 20, 0.02 at 101, and each rises as trees are added, while the training error of 0.1 keeps falling](visuals/boost-rate.json)

The learning rate η sets how much of each tree is added. A smaller η takes more trees. Too many trees [overfit](wiki:overfitting): training error keeps falling, and validation error falls and rises. The number of trees is chosen on validation data.

- **Lowest validation error** (150 subscribers to train, 300 to validate): 0.840 at 3 trees for η = 0.5, 0.805 at 20 for η = 0.1, 0.808 at 101 for η = 0.02.
- **Run on to 300 trees**: validation 1.429, 1.046 and 0.886, while training for η = 0.1 falls to 0.169.
- **Test**, 300 other subscribers, at each minimum: 0.809, 0.814 and 0.820. Nothing was picked on them. Over 30 other draws the means were 0.812, 0.802 and 0.803: this order is luck.
- **On those 30 draws**: lowest at 2 to 8 trees (η = 0.5), 14 to 48 (0.1) and 69 to 237 (0.02), and higher at 300 trees in 88 of the 90 runs.

> **More detail.**
>
> - **Early stopping**: train until validation has not improved for a while, then keep the best number of trees, as for [regularization](wiki:regularization#early-stopping).
> - The three minima are within 0.04. A small η mainly buys a smoother path and more trees, at more cost.

## What the libraries add

![24 subscribers by average stars: a cut tried between every two values, 23 of them, then four bins of values and only 3 cuts left to try](visuals/boost-bins.json)

Libraries speed boosting up and add penalties. They put each column's values in **bins** (a histogram) and try cuts only between bins. They handle **missing values** and put a **cost on leaves**.

- **Bins**: at most 255 or 256 for a column, by default, so a column of 50,000 different values costs the same to try as one of 255: the cuts to try are the bins', not the rows'.
- **[Missing values](wiki:features#a-missing-value)**: XGBoost and scikit-learn's histogram version learn, at each split, which side rows with no value go to. LightGBM has missing values on by default (`use_missing`).
- **A cost for each leaf**: XGBoost adds γ for every leaf and λ on the leaf values. LightGBM asks a minimum gain for a split and has λ₁ and λ₂. scikit-learn's has an L2 term.

> **More detail.**
>
> - In XGBoost 3.5 `tree_method` `auto` is the same as `hist`. LightGBM grows the leaf with the most gain next, with 31 leaves by default.
> - XGBoost and LightGBM also use the loss's second slope, to choose cuts and to set the leaf values, not only its first.
> - These are the pages of the day; names and defaults change between versions.

## Boosted trees on tables

![What to try first on a table of medium size, a table with a few rows, images, sound and text, a very large table, and when a model must be explained](visuals/boost-tables.json)

On a table of rows and columns, boosted trees are often the first thing to try, and often hard to beat. It is a good first try, not a rule: it holds under conditions.

- **Medium-sized tables**: in one study of 45 tables, with about 10,000 rows, tree models stayed ahead of networks, tuning counted. Its title is "Why do tree-based models still outperform deep learning on tabular data?"
- **Why trees fit**: no scaling, mixed columns, and little harm from useless columns.
- **A network instead**: for images, sound and text, which are not columns: see [Deep learning](wiki:deep-learning).
- **Neither wins everywhere**: for a very large table or a few rows, try both and compare on validation data.

> **More detail.**
>
> - A few rows favour a simple model such as [logistic regression](wiki:logistic-regression), which has fewer things to fit.
> - A table with columns that need to be explained to a person may call for a tree, or logistic regression.

## Which settings to tune first

![The settings of a boosted model in a common order: trees with early stopping, depth, smallest leaf, sampling, penalties and learning rate](visuals/boost-tuning.json)

Each setting is chosen on validation data, and the test set is used once at the end. Order matters less than doing it on held-back data; this one is common.

- **Trees**: set a rate, such as 0.1, and let early stopping choose the number.
- **Size of a tree**: depth or number of leaves, and the smallest leaf.
- **Randomness**: a part of the rows and of the columns for each tree.
- **Last**: penalties, then a lower rate with more trees, which XGBoost's and LightGBM's guides advise for accuracy.

> **More detail.**
>
> - XGBoost's guide groups `max_depth`, `min_child_weight` and `gamma` as direct control of complexity, and `subsample` and `colsample_bytree` as randomness.
> - The order is advice, not a result: on another table another setting can matter first.
