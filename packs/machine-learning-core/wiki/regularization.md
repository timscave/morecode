+++
title = "Regularization"
topics = ["Classical models"]
order = 2
+++

![A curve of degree 9 through twelve recipes' ratings swings off the chart; as the penalty λ grows it calms down, and at λ = 10 it is flat](visuals/regular-calm.json)

**Regularization** keeps a model simple by making large weights cost something in training.

A curve of degree 9 through the stars that twelve [Potlark](wiki:classical-models#the-company-in-these-lessons) recipes got swings wildly, [overfitting](wiki:overfitting); a penalty on its weights calms it.

- **No penalty**: the curve misses the twelve by 0.001 (mean squared error, in stars squared), and swings off the chart.
- **λ**, the strength of the penalty: the larger it is, the more a weight costs.
- **λ = 0.1**: a calm hump, highest at 38 minutes, and 0.071 on the twelve.
- **Too much**: at λ = 10 every weight is near 0, and the curve is flat at the average, 3.86 stars.

> **More detail.**
>
> - The curve is ŷ = b + w₁u + w₂u² + … + w₉u⁹, with u the cooking time scaled to −1 to 1: one feature, and nine weights.
> - Its error on the twelve recipes is measured on the training data, so it can only rise with λ. Whether the curve guesses other recipes better is measured on others ([below](#choosing-the-strength)).
> - scikit-learn calls the strength `alpha`, in `LogisticRegression`, where it replaces `C`, which is 1/`alpha`, from version 1.10. Each scales its loss in its own way, so an `alpha` is not this page's λ.

## The loss with its penalty

![The penalty of one weight from −2 to 2: L2, its square, is nearly flat near 0, and L1, its size, keeps the same slope down to 0](visuals/regular-penalty.json)

Training makes the sum of two things small: the model's own loss, and λ times a penalty on its weights. L2 charges each weight its square, and L1 its size.

$$
\text{loss} + λ \sum_{j=1}^{k} w_j^2
$$

Here the loss is the model's own, such as the mean squared error or the log loss, λ is the strength, and w₁ to wₖ are its k weights. This is the L2 penalty.

$$
\text{loss} + λ \sum_{j=1}^{k} |w_j|
$$

The same letters, with |wⱼ| the size of a weight, its sign left out. This is L1: a weight of 0.1 costs 0.1 here, and 0.01 with L2.

- **L2, ridge**: a big weight costs much, a small one almost nothing.
- **L1, lasso**: every step towards 0 saves as much, from any size down to 0.
- **Not the bias**: b is left out, as it only moves every prediction up or down.
- **One scale first**: a distance in km needs a weight 1,000 times that of one in m, and would pay more of the penalty.

> **More detail.**
>
> - The penalty is for training only. To say how good a model is, measure it without the penalty, on validation or test data.
> - In [gradient descent](wiki:gradient-descent), L2 multiplies every weight by 1 − 2ηλ at each step before the usual one, hence its other name, **[weight decay](wiki:optimizers#weight-decay-in-adam-and-adamw)**. Many books put λ/2 in front, and get 1 − ηλ.

## Smaller weights, or none

![The five weights of the cancel model as λ grows: with L2 all five get smaller, with L1 recipes, then subscribed, then late boxes reach exactly 0](visuals/regular-weights.json)

As λ grows, L2 makes the weights smaller and leaves none at 0. L1 sets the weakest to exactly 0, one after another, so the model uses fewer features.

- **The cancel model**: 600 subscribers, with weeks away, stars, late boxes, weeks subscribed and recipes in a box, each scaled to the same spread.
- **Recipes in a box** do nothing in these made-up data. L1 drops them first, at λ = 0.01.
- **At λ = 0.03** L1 keeps weeks away and stars; L2 keeps all five, the smallest −0.01.
- **Why exactly 0**: near 0, L1's push stays the same and L2's fades, as in the picture above.

> **More detail.**
>
> - Late boxes and weeks subscribed do count a little in these data, and L1 drops them too at λ = 0.03: a weight of 0 doesn't prove that a feature is useless.
> - Each feature was scaled to a mean of 0 and a standard deviation of 1, so each weight is for one standard deviation of its feature.
> - Of two features that say nearly the same, L1 often keeps one and sets the other to 0, which one depending on small differences in the data.

## Choosing the strength

![The training and validation errors of the recipe curve for λ from 0.00001 to 1,000: training only rises, validation falls to 0.079 at λ = 0.1 and rises again](visuals/regular-strength.json)

λ is not learned from the training data, on which a smaller λ always fits better. It is chosen on a **validation set**: examples kept aside, on which each λ tried is measured.

- **Tried**: λ = 0.0001, 0.001, 0.01, 0.1 and 1, each ten times the last.
- **Training error** only rises, from 0.009 to 0.178.
- **Validation error**, on twelve other recipes, falls and then rises: 0.522, 0.259, 0.105, 0.079, 0.230.
- **Kept**: λ = 0.1. A test set, used once, then says how good the model is.

> **More detail.**
>
> - Try values ten times apart first, then closer ones around the best. With four values in each factor of ten, this curve's best is near λ = 0.06, with 0.074.
> - With few examples, each λ can be tried on several splits in turn, which is **[cross-validation](wiki:data-splits-and-leakage#cross-validation)**.

## Early stopping

![Gradient descent on the recipe curve for 300 steps: the training error keeps falling, the validation error is lowest at step 45 and then rises](visuals/regular-early.json)

Gradient descent can stop before it overfits. Its weights start small, and the longer it runs, the more freely they fit the training recipes, noise and all: stop where the validation error is lowest.

- **Step 0**: a flat curve at the average, 0.216 on training and 0.311 on validation.
- **Step 45**: the lowest validation error, 0.078, with 0.059 on training.
- **After it**: training falls to 0.027 by step 300, while validation rises to 0.115.
- **Keep the best**: save the weights of the lowest validation error, and go back to them.

> **More detail.**
>
> - Here there is no penalty, and the learning rate η is 0.1. It works for models trained in steps, such as networks and boosted trees.
> - The validation error goes up and down a little from step to step, so training usually stops only after it has not improved for a while, and then goes back to the best weights.

## Ridge, lasso or elastic net

![A table of the three penalties on the cancel model with λ = 0.03: ridge keeps 5 features of 5, lasso 2 and elastic net 3, and when to use each](visuals/regular-choose.json)

The three keep a different number of the cancel model's five features at λ = 0.03: ridge all 5, elastic net 3, lasso 2. Choose by whether every feature should help a little, or the model should use a short list.

- **Ridge (L2)**: many features that each help a little, or several that say the same: it shares the weight among them.
- **Lasso (L1)**: a model that uses few features, to explain it or to compute it cheaply.
- **Elastic net**: both penalties, with a share of each. It drops features like lasso and keeps look-alikes together.
- **The strength of each**, and the share of elastic net, are chosen on the validation set.

> **More detail.**
>
> - Elastic net here is half L1 and half L2, on the same λ.
> - With more features than examples, lasso keeps at most as many features as there are examples; elastic net can keep more.
