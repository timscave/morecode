+++
title = "Classical models"
topics = ["Classical models"]
overview = "Models for tables of numbers and names: chances, trees, neighbors, groups and fewer columns"
+++

![A table with one row for each Potlark subscriber: the box, weeks away, average stars, and whether they cancelled](visuals/classical-table.json)

Classical models learn from tables: a row for each example, a column for each feature. They train in seconds or minutes, and many teams try them first on such data.

- **A yes or no**, such as whether a subscriber cancels: logistic regression, trees, forests.
- **Penalties** that keep a model from fitting noise.
- **No answer given**: groups of similar subscribers, and fewer columns that say most of what many do.

> **More detail.**
>
> - On images, sound and text, networks usually do better ([Deep learning](wiki:deep-learning)). On tables, boosted trees are often hard to beat.
> - The lessons name scikit-learn as an example. You can follow each without it.

## The company in these lessons

![Potlark's numbers: 200,000 subscribers, 150,000 boxes a week, and 20,000 cancels within four weeks](visuals/classical-potlark.json)

**Potlark** is a made-up meal-kit subscription: each week it sends a box of recipes with their ingredients, unless the subscriber skips that week. Its numbers are assumptions.

- **A subscriber** picks a box, Classic, Veggie or Quick, for 1, 2 or 4 people.
- **Each week** they take a box or skip it, and can give each recipe 1 to 5 stars.
- **A cancel**: 1 subscriber in 10 cancels within four weeks.

> **More detail.**
>
> - 200,000 subscribers, of whom 3 in 4 take a box in a week: 150,000 boxes. 1 in 10 of the 200,000 is 20,000 cancels.
> - A subscriber's row has 50 columns: 10 about the account and its boxes, and the stars given to 40 recipes of the menu.
> - The cancel model gives every subscriber a chance to cancel each week. Those above a threshold get an offer.

## The lessons of Classical models

- [Logistic regression](wiki:logistic-regression): the chance of a yes, the log loss that trains it, and what its weights mean.
- [Regularization](wiki:regularization): penalties on large weights, how strong to make them, and stopping training early.
- [Decision trees](wiki:decision-trees): questions one at a time, how the first is chosen, and why a tree grown to the end overfits.
- [Bagging and random forests](wiki:random-forests): many trees that vote, why they must differ, and the rows left out that test them.
- [Gradient boosting](wiki:gradient-boosting): trees that correct each other, the learning rate, and when to try it first.
- [Nearest neighbors and SVMs](wiki:neighbors-and-svms): a vote of the nearest rows, k, scaling, the widest street between groups, soft margins and kernels.
- [Clustering](wiki:clustering): k-means and its start, how many groups, groups that are not round, and DBSCAN.
- [PCA and dimensionality reduction](wiki:dimensionality-reduction): the directions of most spread, scaling, how many to keep, and maps that mislead.
