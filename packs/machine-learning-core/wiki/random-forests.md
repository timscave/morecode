+++
title = "Bagging and random forests"
topics = ["Classical models"]
order = 4
+++

![Voters that are each right 60% of the time and err independently: 3 are right together with chance 0.648, 11 with 0.753, 101 with 0.979, while voters right only 45% of the time get worse](visuals/forest-voters.json)

A **forest** is many trees that vote. [Potlark](wiki:classical-models#the-company-in-these-lessons) uses it for the same question, whether a subscriber cancels. A forest is right more often than one tree, for a reason a calculation shows.

- **Independent voters**: if each voter is right 60% of the time and they err independently, a majority of 3 is right 64.8% of the time, 11 75.3%, 31 87.2% and 101 97.9%.
- **Right more than half the time**: voters right only 45% of the time get worse with their number, 15.6% right for 101.
- **Alike**: voters that make the same mistakes are right 60% of the time, however many.
- **Trees are not independent.** They learn from the same subscribers, so a forest lands between the two lines: the rest of the lesson is how to make the trees differ.
- **The samples** of this lesson have about 1 in 3 who cancel (108 of the 300 below), not Potlark's 1 in 10, so that there are cancels to learn from.

> **More detail.**
>
> - The calculation is the chance that more than half of n voters are right, adding up the ways: for 3 voters, 0.6³ + 3 × 0.6² × 0.4.
> - The 60% and the 45% are assumed. A real forest's trees are each right more than half the time, and each is a little different.

## Rows drawn with replacement

![A forest draws 8 times from 8 subscribers for each of 3 trees: 5 different subscribers each, the others left out, and the trees vote 2 to 1 for cancels](visuals/forest-bootstrap.json)

Each tree is grown on its own **bootstrap sample**: as many draws as there are subscribers, each put back after it is drawn. Some are drawn twice or more, some never. The forest's answer is the vote of its trees.

- **8 subscribers**, 3 of whom cancelled. Each of the 3 trees drew 5 different ones and left 3 out.
- **Left out**: 8 × (7/8)⁸ = 2.75 on average, 34.4%, so 5.25 of 8 are drawn. For 40 subscribers 36.3% are left out, and for very many, 1/e, 36.8%.
- **The vote**: the three trees ask different first questions (`weeks ≤ 2`, `weeks ≤ 1`, `stars ≤ 1.8`). For a new subscriber, 1 week away with 1.5 stars, they say cancels, stays, cancels: the vote is cancels.

> **More detail.**
>
> - A vote can also be the average of each tree's chance, its leaf's share of cancels. Both are used.
> - **Bagging** is this on its own: trees on bootstrap samples, voting. A random forest adds the random columns of the next part.

## Random columns at each question

![The first question of 100 trees on 300 subscribers: with all 5 columns, trees start with 3 of them; with 2 random columns at each question, with 4](visuals/forest-columns.json)

Bootstrap samples alone leave the trees alike: two columns start almost all of them. A **random forest** lets each question choose among only a few columns drawn at random, here 2 of 5.

- **All 5 columns**: 65 trees of 100 start with weeks away, 34 with stars, 1 with late boxes.
- **2 of 5**: 46 start with weeks away, 30 with stars, 13 with late boxes, 11 with weeks subscribed.
- **Agree less**: on 6 training sets of 300, two trees agree on 76.0% of 1,000 new subscribers with all columns, and 72.4% with 2 of 5. Less alike, so more to gain from a vote.
- **Not free**: each tree alone is a little worse, as it is denied its best column at times.

> **More detail.**
>
> - A common choice is about the square root of the number of columns. It is a setting to tune: fewer columns make the trees less alike and each one weaker.
> - A forest of 51 trees was wrong less often than with all columns in 5 of these 6 training sets, not in all.

## Rows left out: out of bag

![For six of 400 subscribers: how many of 100 trees never saw them, how many of those say cancels, their vote and the truth; 22.8% wrong out of bag against 25.3% on 1,000 new subscribers](visuals/forest-oob.json)

A tree never saw about 37% of the subscribers, so they test it for free. For each subscriber only the trees that **left them out** vote, and the share they get wrong is the **out-of-bag** error.

- **4001** was left out by 37 of the 100 trees. 11 of those 37 say cancels, so the vote is no, and 4001 stayed.
- **All 400**: 91 wrong, 22.8%, from votes of trees that never saw the subscriber: an estimate made with no data held back.
- **New subscribers**: 253 of 1,000 wrong, 25.3%, as a check.
- **Close, not equal**: on 40 other training sets the two shares were 2.2 points apart on average, up to 5.2, either way: new subscribers were higher in 24 of the 40.

> **More detail.**
>
> - Each subscriber is out of bag for about 36.7% of the trees here, as (399/400)⁴⁰⁰ says.
> - Use it to choose settings without a validation set. A setting picked on it has used it up, as with any data: report on a test set.

## More trees

![With more trees the variance of the forest's answer falls from 0.137 for one tree to 0.018 for 99, and the share wrong falls from 28.0% to 20.7% and flattens](visuals/forest-more.json)

Averaging trees takes out the part of their error that comes from the luck of the draw, the [**variance**](wiki:overfitting#bias-and-variance). With more trees it falls toward a floor above 0. Adding trees does not make a forest overfit more.

- **Variance** of a subscriber's chance, over 24 training sets of 300: 0.137 for 1 tree, 0.027 for 11, 0.020 for 31, 0.018 for 99.
- **Share wrong** on 500 new subscribers: 28.0%, 22.1%, 21.4%, 20.7%. After 31 trees it stays within 1.2 points.
- **A floor**: the trees share their errors, which more trees cannot average away.
- **Cost**: each tree takes time to train and answer with. Gradient boosting, [next](wiki:gradient-boosting), can get worse with trees.

> **More detail.**
>
> - Each point is the mean over 24 training sets. A single forest wiggles around the curve.
> - A single deep tree does overfit, as [the lesson on trees](wiki:decision-trees#a-tree-grown-to-the-end) showed. The forest's help is the average, not a smaller tree.

## Which columns matter

![The impurity importance and the permutation importance of six columns: signup minute has no effect, yet takes 19% of the impurity and costs 0.8 points when shuffled](visuals/forest-importance.json)

Two answers to "which columns does the forest use?". **Impurity importance** adds up what each column took off the Gini as the trees grew. **Permutation importance** shuffles a column on new subscribers and measures how much worse the forest gets.

- **Signup minute**, a made-up column of 731 different values among 1,000 subscribers, with no effect: 19% of the impurity, and 0.8 points of share wrong when shuffled, which is noise.
- **Weeks subscribed** has many values too (150): 18% of the impurity, and −1.0 shuffled. Its true effect in the made-up rule is small; the same pattern.
- **Recipes in a box**, 2 values, no effect: 3% and −0.4.
- **Weeks away and stars** lead in both: 25% and 29%, and 14.1 and 9.1 points.
- **Over 30 draws**, signup minute's impurity share was 16% to 20%. Shuffling it moved the share wrong by about 0.5 points either way, up to 1.5: noise, so 0.8 says nothing.

> **More detail.**
>
> - Impurity importance is computed on the training rows and favours columns with many values, as scikit-learn's guide says; its permutation importance is `sklearn.inspection.permutation_importance`, and can be done on new data.
> - Two columns that say the same share the credit, so each looks less important than both together. Neither tells a cause.
