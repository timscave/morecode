+++
title = "Nearest neighbors and SVMs"
topics = ["Classical models"]
order = 6
+++

![48 Potlark subscribers by weeks away and stars, both scaled, with a new subscriber and the ring around its 5 nearest: 4 who cancelled and 1 who stayed](visuals/margin-neighbors.json)

**Nearest neighbors** finds the k training rows most like a new row and lets them vote. [Potlark](wiki:classical-models#the-company-in-these-lessons) asks whether a subscriber 6 weeks away, who gives 3.5 stars, cancels. There is nothing to train: the model is the rows.

$$
d = \sqrt{(x_1 - x_1')^2 + (x_2 - x_2')^2 + \dots}
$$

Here d is the distance between two subscribers, x₁, x₂ and so on are the columns of one of them, and x₁′, x₂′ the same columns of the other.

- **Scale first**: each column is shifted and scaled with the training rows' mean and spread. Otherwise a column in large numbers decides the distance. Here, without scaling, the 5 nearest would share only 3 subscribers with these 5.
- **The vote**: 4 of the 5 nearest cancelled, so the answer is cancels, a rough chance of 0.8. It comes from 5 subscribers, so it is a thin one.
- **Ties** are avoided with an odd k when there are two answers.

> **More detail.**
>
> - These 48 subscribers are made up for the lesson, and 17 of them cancelled: about 1 in 3, not Potlark's 1 in 10, so there are cancels to learn from.
> - The nearest ones are 0.74, 1.08, 1.23, 1.26 and 1.31 away. The next is 1.47.

## Choosing k

![The same 48 subscribers with the line where the vote changes, for k = 1, k = 11 and k = 48, with the share of validation subscribers wrong under each](visuals/margin-k.json)

**k** is the number of neighbors that vote. It is a setting, so it is chosen on validation data, never on the rows that vote.

- **k = 1**: every training subscriber is its own nearest neighbor, so none is wrong on the 48 (these 48 have no two equal rows). On 300 validation subscribers 25.3% are wrong: the line wraps every one, noise included.
- **k = all 48**: everyone gets the same 48 votes, so the answer is the majority, stays. 35.4% of the 48 and 34.3% of the validation rows are wrong. The line is gone.
- **In between**: of 25 values of k tried (the odd numbers up to 47, and 48), k = 11 had the fewest wrong on validation, 19.0%. On 300 other subscribers that chose nothing, 21.0% were wrong.
- **Luck**: over 100 other draws of the three sets, the k chosen on validation was anywhere from 1 to 39, and it beat k = 1 on the test rows in 88 of 100 draws and k = 48 in all 100. The mean wrong was 22.6%, against 28.2% and 33.1%.

> **More detail.**
>
> - With k = 1 or with k the whole table, the model is either all noise or no detail: the same trade as [overfitting](wiki:overfitting).
> - The test set has 26.3% cancels, so the answer "stays" is wrong on 26.3% there.

## Many columns

![The nearest subscriber's distance divided by the farthest, for 2 to 50 columns: it rises from 0.05 to 0.63 for independent columns, and from 0.04 to 0.26 for columns that move together](visuals/margin-dimensions.json)

With more columns, the nearest subscriber is not much nearer than the farthest, and a vote of "the nearest" says less. This happens when the columns are independent of each other.

- **Independent columns**: the nearest was 0.05 times as far as the farthest with 2 columns, and 0.63 times with 50. 1 would be all at one distance.
- **Columns that move together**: when 50 columns are mixes of 5 hidden tastes plus noise, the number reached 0.26, not 0.63.
- **A real table** can lie anywhere between the two, so check how alike its distances are before trusting a vote.
- **Fewer columns** help: keep the ones that matter, or [reduce them](wiki:dimensionality-reduction).

> **More detail.**
>
> - Each number is the mean over 200 subscribers, each compared with 150 others, in 10 samples. The data are made up.
> - A search that must not read every row, as [vector search](wiki:vector-search) does for texts, gives up some answers for speed.

## The widest street

![14 subscribers: three lines that separate them with streets 0.87, 0.96 and 0.25 wide, then the widest one, 1.27, with 3 subscribers on its edges, and what moves and what does not when subscribers move](visuals/margin-street.json)

A **support vector machine** (SVM) picks, of the lines that separate the groups, the one with the widest **street**: the empty band either side of it. The subscribers on the edges of the street are the **support vectors**.

$$
\text{width} = \frac{2}{\lVert w \rVert}
$$

Here w is the line's weights, the numbers that multiply the columns, and ‖w‖ is their length. The weights are scaled so that the subscribers on the edges score +1 and −1; a longer w is a narrower street.

- **The 14 subscribers**: many lines separate them; three have streets of 0.87, 0.96 and 0.25. The widest is 1.27, found by trying every line that 2 or 3 of them fix.
- **Three on the edges** are the support vectors. Alone, they give the same line.
- **Move another subscriber** 0.91 closer, still outside the street: nothing changes. Move a support vector 0.45 closer: the line turns, and the street narrows to 1.00.
- **Scale first**, as for neighbors: an SVM is not the same under a change of units.

> **More detail.**
>
> - A wide street is a model that has room for new subscribers to be a little different from the ones it was fitted to.
> - This works when a line separates the groups. The next section is for when it does not.

## A soft margin

![The 48 subscribers with a line for C = 0.1, 1 and 100, the street each makes, and the subscribers inside it or wrong marked with a ring](visuals/margin-soft.json)

Real subscribers are not separated by a line. A **soft margin** lets some be inside the street or on the wrong side, at a price. **C** is how much each costs: a larger C allows fewer, and makes the street narrower.

- **C = 0.1**: a street 2.68 wide; 29 of the 48 are inside it or on the wrong side, 10 on the wrong side. 19.3% of the 300 validation subscribers are wrong.
- **C = 1**: 1.65 wide, 24 inside or wrong, 8 on the wrong side, and 18.0% wrong on validation: the lowest of the 8 values tried (0.01 to 100).
- **C = 100**: 1.05 wide, 21 inside or wrong, 10 wrong, 19.3% on validation.
- **C is chosen on validation data**. With C = 1, 21.0% of 300 test subscribers were wrong. At C = 0.01 the line says stays for everyone, wrong on 17 of 48.

> **More detail.**
>
> - A larger C is a weaker [regularization](wiki:regularization). In scikit-learn, C is inversely related to the strength of the penalty.
> - From C = 0.1 up, the validation error stayed between 18.0% and 19.7%: the choice mattered little once C was not too small.

## Kernels

![24 subscribers in two rings that no line separates, a third column z that lets a flat cut do it, and the circle that cut makes back in two columns](visuals/margin-kernel.json)

When no line separates the groups, add a column made from the others. With **z = weeks² + stars²**, the stayed subscribers are all under 1.2 and the cancelled all over 2.3, so a flat cut between them works. Back in two columns, that cut is a circle.

- **Two columns**: the best soft line is wrong on 6 of the 24 rings subscribers and 67 of 200 new ones.
- **A third column**: a plane is wrong on 0 of 24 and 12 of 200 new subscribers.
- **A kernel** gives the products of the subscribers' rows as if the extra columns were written out, without writing them. An RBF kernel makes a boundary of curves; it was wrong on 0 of 24 and 14 of 200, with 18 support vectors.
- **γ**, the kernel's reach, is another setting for validation data. Here it was set by the rule 1 ÷ (columns × variance of the values), 0.40.

> **More detail.**
>
> - The kernel trick works because the SVM only uses products of pairs of rows, and the kernel computes that product of the extra columns directly.
> - 12 and 14 wrong out of the same 200 are close: one draw of 200 does not say which of the two is better.

## What each costs

![For 200,000 subscribers and 50 columns: a nearest-neighbors prediction takes 10 million products, a linear SVM 50, a kernel SVM one for each support vector](visuals/margin-costs.json)

Nearest neighbors does nothing at training and everything at prediction: each new subscriber is compared with all n rows of d columns. An SVM pays when training and predicts fast.

- **Nearest neighbors**: n × d = 200,000 × 50 = 10 million products for each prediction at Potlark.
- **Linear SVM**: 50, one product for each column.
- **Kernel SVM**: one kernel for each support vector s, times d: 1 million for s = 20,000, assumed.
- **Training**: a kernel SVM's time grows between n² and n³ in the rows, so with many rows a linear SVM may be the one that is affordable.
- **In scikit-learn**: `KNeighborsClassifier` uses k = 5 and the straight-line distance; `SVC` uses C = 1.0, an RBF kernel, and γ = `scale`. Its time is between d × n² and d × n³, and `LinearSVC` is nearly linear in n.

> **More detail.**
>
> - For a big table of n rows, nearest neighbors can use an index to skip most rows, as in [vector search](wiki:vector-search), at the price of sometimes missing the nearest.
> - Trees, forests and boosting on a table need no scaling; neighbors and SVMs do.
