+++
title = "Nearest neighbors and SVMs"
topics = ["Classical models"]
order = 6
+++

![48 Potlark subscribers by weeks away and stars, both scaled, with a new subscriber and the ring around its 5 nearest: 4 who cancelled and 1 who stayed](visuals/margin-neighbors.json)

**Nearest neighbors** finds the k training rows most like a new row and lets them vote. [Potlark](wiki:classical-models#the-company-in-these-lessons) asks whether a subscriber 6 weeks away, who gives 3.5 stars, cancels. There is nothing to train: the model is the rows.

$$
\text{dist} = \sqrt{(x_1 - x_1')^2 + (x_2 - x_2')^2 + \dots}
$$

Here dist is the distance between two subscribers, x₁, x₂ and so on are the columns of one of them, and x₁′, x₂′ the same columns of the other.

- **[Scale first](wiki:features#which-models-need-scaling)**: each column is shifted and scaled with the training rows' mean and spread. Otherwise a column in large numbers decides the distance. Here, without scaling, the 5 nearest would share only 3 subscribers with these 5.
- **The vote**: 4 of the 5 nearest cancelled, so the answer is cancels, a rough chance of 0.8. It comes from 5 subscribers, so it is a thin one.
- **Two answers**: an odd k cannot tie.

> **More detail.**
>
> - These 48 subscribers are made up for the lesson, and 17 of them cancelled: about 1 in 3, not Potlark's 1 in 10, so there are cancels to learn from.
> - The nearest ones are 0.74, 1.08, 1.23, 1.26 and 1.31 away. The next is 1.47.

## Choosing k

![The same 48 subscribers with the line where the vote changes, for k = 1, k = 11 and k = 48, with the share of validation subscribers wrong under each](visuals/margin-k.json)

**k** is the number of neighbors that vote. It is a setting, so it is chosen on validation data, not on the rows that vote: with k = 1 each of them votes for itself.

- **k = 1**: every training subscriber is its own nearest neighbor, so none is wrong on the 48 (these 48 have no two equal rows). On 300 validation subscribers 25.3% are wrong: the line wraps every one, noise included.
- **k = all 48**: everyone gets the same 48 votes, so the answer is the majority, stays. 35.4% of the 48 and 34.3% of the validation rows are wrong. The line is gone.
- **In between**: k = 11 had the fewest wrong on validation of the 25 values tried, 19.0%. On 300 test subscribers, which chose nothing, 21.0% were wrong.
- **Luck**: over 100 other draws, the chosen k beat k = 1 on the test rows in 88 and k = 48 in every one: 22.6% wrong on average, against 28.2% and 33.1%.

> **More detail.**
>
> - k = 1 keeps all the noise and k = 48 no detail: the same trade as [overfitting](wiki:overfitting). The 25 values of k were the odd numbers to 47, and 48.
> - On those 100 draws the chosen k ranged from 1 to 39. The test set has 26.3% cancels, so "stays" is wrong on 26.3% there.

## Many columns

![The nearest subscriber's distance divided by the farthest, for 2 to 50 columns: it rises from under 0.05 to 0.63 for independent columns, and from 0.04 to 0.26 for columns that move together](visuals/margin-dimensions.json)

With more columns, the nearest subscriber is not much nearer than the farthest, and a vote of "the nearest" says less. Here is how much, for made-up columns.

- **Independent columns**: the nearest was under 0.05 times as far as the farthest with 2 columns, and 0.63 times with 50. 1 would be all at one distance.
- **Columns that move together**: when 50 columns are mixes of 5 hidden tastes plus noise, the number reached 0.26, not 0.63.
- **A real table** can differ from both, so check how alike its distances are before trusting a vote.
- **Fewer columns** help: keep the ones that matter, or [reduce them](wiki:dimensionality-reduction).

> **More detail.**
>
> - Each number is the mean over 200 subscribers, each compared with 150 others, in 10 samples. The data are made up.
> - A search that must not read every row, as [vector search](wiki:vector-search) does for texts, gives up some answers for speed.

## The widest street

![14 subscribers: three lines that separate them with streets 0.87, 0.96 and 0.25 wide, then the widest one, 1.27, with 3 subscribers on its edges, and what moves and what does not when subscribers move](visuals/margin-street.json)

A **support vector machine** (SVM) picks, of the lines that separate the groups, the one with the widest **street**: the empty band either side of it. **Support vectors** are the subscribers the street is pressed against, those touching its edges.

$$
\text{width} = \frac{2}{\lVert w \rVert}
$$

Here w is the line's weights, the numbers that multiply the columns, and ‖w‖ is their length. The weights are scaled so that the subscribers on the edges score +1 and −1; a longer w is a narrower street.

- **The 14 subscribers**: many lines separate them, with streets such as 0.87, 0.96 and 0.25. The widest, 1.27, has 3 support vectors; alone, they give the same line.
- **Take any other subscriber away**, or move one about outside the street, and the line stays: one 0.91 closer changed nothing.
- **Move a support vector** 0.45 closer: the line turns and the street narrows to 1.00.
- **Scale first**, as for neighbors: an SVM is not the same under a change of units.

> **More detail.**
>
> - A wide street is a model that has room for new subscribers to be a little different from the ones it was fitted to.
> - This works when a line separates the groups. The next section is for when it does not.

## A soft margin

![The 48 subscribers with a line for C = 0.1, 1 and 100, the street each makes, and the subscribers inside it or wrong marked with a ring](visuals/margin-soft.json)

Real subscribers are not separated by a line. A **soft margin** lets a subscriber stand inside the street, or across the line, if it pays a price. **C** is that price: a larger C charges more for each, so here fewer are in the street or wrong.

- **C = 0.1, 1 and 100**: the street narrows from 2.68 to 1.65 to 1.05 wide, and the subscribers inside it or wrong fall from 29 to 24 to 21.
- **C is chosen on validation data**: C = 1 had the fewest wrong of the 8 values tried (18.0%); the other two, 19.3%.
- **On 300 test subscribers**, which chose nothing, C = 1 was wrong on 21.0%.

> **More detail.**
>
> - A larger C is a weaker [regularization](wiki:regularization). The wrong side count is not steady: 8 at C = 1 and 10 at C = 100.
> - From C = 0.1 up, validation error stayed between 18.0% and 19.7%. At C = 0.01 the line says stays for everyone, wrong on 17 of 48.

## Kernels

![24 subscribers, a disk and a ring around it that no line separates, a third column t that lets a flat cut do it, and the circle that cut makes back in two columns](visuals/margin-kernel.json)

When no line separates the groups, add a column made from the others. With **t = weeks² + stars²**, the stayed subscribers are all under 1.3 and the cancelled all over 2.2, so a flat cut between them works. Back in two columns, that cut is a circle.

- **Two columns**: the best soft line is wrong on 6 of the 24 subscribers and 67 of 200 new ones.
- **A third column**: a plane is wrong on 0 of 24 and 12 of 200 new subscribers.
- **A kernel** gives the products of the subscribers' rows as if the extra columns were written out, without writing them. An RBF kernel was wrong on 0 of 24 and 14 of 200.
- **γ**, how short the kernel's reach is, is another setting for validation data: a larger γ lets only near subscribers count. Here it was set by the rule 1 ÷ (columns × variance of the values), 0.40.

> **More detail.**
>
> - The kernel trick works because the SVM only uses products of pairs of rows, and the kernel computes that product of the extra columns directly.
> - The kernel kept 18 support vectors. Over 100 other draws of the 24, the plane averaged 13.3 wrong of 200 and the kernel 17.0.

## What each costs

![For 200,000 subscribers and 50 columns: a nearest-neighbors prediction takes 10 million products, a linear SVM 50, a kernel SVM one for each support vector](visuals/margin-costs.json)

Nearest neighbors does nothing at training and everything at prediction: each new subscriber is compared with all n rows of d columns. An SVM pays at training; then a linear one needs d products for a prediction, a kernel one s × d, for s support vectors (up to n).

- **Nearest neighbors**: n × d = 200,000 × 50 = 10 million products for each prediction at Potlark.
- **Linear SVM**: 50, one product for each column.
- **Kernel SVM**: s × d, 1 million for s = 20,000 (assumed).
- **Many rows**: a kernel SVM trains slowly, so a linear SVM may be the one that is affordable.
- **In scikit-learn**: `KNeighborsClassifier` has k = 5 by default. `SVC` has C = 1.0, an RBF kernel and γ = `scale`, and trains in between d × n² and d × n³; `LinearSVC` is nearly linear in n.

> **More detail.**
>
> - For a big table of n rows, nearest neighbors can use an index to skip most rows, as in [vector search](wiki:vector-search), at the price of sometimes missing the nearest.
> - Trees, forests and boosting on a table need no scaling; neighbors and SVMs do.
