+++
title = "Logistic regression"
topics = ["Classical models"]
order = 1
+++

![Ten Potlark subscribers by weeks since their last box: a straight line gives 1.40, and the sigmoid bends the score into a chance between 0 and 1](visuals/logreg-sigmoid.json)

**Logistic regression** predicts the chance of a yes. [Potlark](wiki:classical-models#the-company-in-these-lessons), our example meal-kit subscription, uses it to find the subscribers who are about to cancel, from the weeks since their last box.

$$
ŷ = \frac{1}{1 + e^{-z}}
$$

Here z = wx + b is a straight line's score, with x the weeks since the last box, w = 0.71 and b = −3.3; e is the number 2.718…, and ŷ is the chance that the subscriber cancels.

> **More detail.**
>
> - A yes or no makes this **classification**. A least-squares line through the 0s and 1s gives numbers below 0 and above 1, which are no chance.
> - The function that bends the score is the **sigmoid**, written σ, so ŷ = σ(wx + b). It is 0.5 at z = 0, and near 0 or 1 far from it.
> - There is no formula that gives w and b at once, as least squares has. [Gradient descent](wiki:gradient-descent) finds them.
> - In scikit-learn this is `LogisticRegression`, whose `predict_proba` gives ŷ. It adds an L2 penalty by itself: `alpha=0` turns it off, as here.

## The decision boundary

![24 subscribers by weeks since their last box and average stars, with the 50% line between the side where the model says cancels and the side where it says stays](visuals/logreg-boundary.json)

A threshold turns the chance into an answer: at 0.5, "cancels" wherever the score is above 0. With two features, the points where the score is exactly 0 make a straight line, the **decision boundary**.

- **Two features**: weeks since the last box, with w₁ = 1.57, and average stars given, with w₂ = −2.54.
- **The 50% line**: every point on it has the score w₁x₁ + w₂x₂ + b = 0.
- **10% and 90%** are lines beside it. Between them the model is unsure.
- **Wrong side**: 2 of the 24 subscribers, on the data the model was trained on.

> **More detail.**
>
> - The threshold need not be 0.5. If a missed cancel costs Potlark more than an offer sent for nothing, it can [act from 0.3](wiki:classification-metrics#choosing-the-threshold-from-the-costs).
> - With three features the boundary is a flat plane, and with more it is the same in more dimensions. It is straight in the features the model is given.

## Log loss

![The loss of one subscriber against the chance the model gave: little for sure and right, a lot for sure and wrong, and 0.47 on average for the ten](visuals/logreg-loss.json)

Training looks for the weights with the lowest **log loss**: for each example, minus the natural log of the chance the model gave to what really happened. Sure and right costs almost nothing, and sure and wrong costs more and more.

$$
\text{log loss} = -\frac{1}{n} \sum_{i=1}^{n} \left( y_i \log ŷ_i + (1 - y_i) \log(1 - ŷ_i) \right)
$$

Here n is how many subscribers there are (10), yᵢ is 1 if subscriber i cancelled and 0 if not, so one of the two terms counts, and ŷᵢ is the model's chance for them.

- **Sure and right**: 0.91 for a subscriber who cancelled costs 0.09.
- **Unsure**: 0.5 costs 0.69, whatever happens.
- **Sure and wrong**: 0.99 for one who stayed costs 4.61. A chance of exactly 0 or 1 that is wrong costs without limit.
- **0.47** for the ten subscribers the model was trained on.

> **More detail.**
>
> - The log loss is also called **cross-entropy**. Its log is of base e.
> - It has no second, worse bottom for gradient descent to stop in. When a line splits the two groups without a mistake, the weights grow without end, unless [a penalty](wiki:regularization) holds them. Its slope for a weight is the mean of (ŷ − y) times the feature.
> - Accuracy counts right answers at a threshold, and the log loss scores the chances themselves: two models with the same accuracy can have very different log losses.

## What a weight means

![A table for 3 to 7 weeks since the last box: each week the odds are multiplied by 2.03, while the chance grows by different amounts](visuals/logreg-odds.json)

A weight is easiest to read on the **odds**: the chance of a yes divided by the chance of a no. One week more adds 0.71 to the score, which multiplies the odds by e to the power 0.71, 2.03, from whatever week it starts.

- **Odds** are ŷ / (1 − ŷ). A chance of 0.558 is odds of 1.26.
- **× 2.03 a week**: 0.31, 0.62, 1.26, 2.56 and 5.18 from week 3 to week 7.
- **Not the chance**: that grows by 0.12 to 0.17 from week to week, and never reaches 1.
- **A negative weight** divides the odds: in the model with two features, w₂ = −2.54, so one star more at the same weeks multiplies them by 0.08.

> **More detail.**
>
> - The score z is the log of the odds, called the **logit**: a chance of 0.5 is odds of 1, and z = 0.
> - As in [linear regression](wiki:linear-regression#what-a-weight-means), weights compare only for features on one scale, and two features that say the same make them unreadable.

## More than two classes

![Three scores, one for each box, become e to their power and then chances: 0.27 for Classic, 0.61 for Veggie and 0.12 for Quick](visuals/logreg-softmax.json)

For one answer out of several, the model has one score for each class, and **softmax** turns the scores into chances that add up to 1. Potlark uses it to guess which of its three boxes a visitor will choose.

- **One score each**: 1.2 for Classic, 2.0 for Veggie and 0.4 for Quick, each from its own weights.
- **e to the power** of each: 3.32, 7.39 and 1.49, all above 0.
- **Divided by their sum**, 12.20: 0.27, 0.61 and 0.12.
- **The largest score wins**: softmax changes the sizes, never the order.

> **More detail.**
>
> - For class k, $$ŷ_k = e^{z_k} / \sum_j e^{z_j}$$. With two classes, it is the sigmoid of the difference between their two scores.
> - Adding the same number to every score changes no chance. Training makes the log loss small, now as −log of the chance given to the true class.
> - Softmax is for one answer out of several. For several yeses at once, such as the tags of a recipe, each tag gets a sigmoid of its own.

## When a straight boundary is not enough

![30 subscribers by weeks subscribed and stars: a straight line gets 11 wrong, and with (weeks − 6)² as a feature the boundary bends round the band and gets 2 wrong](visuals/logreg-curved.json)

The boundary is straight in the features the model gets. When the subscribers who cancel sit in a band of weeks, give the model a feature that bends, or use another kind of model.

- **Straight**: weeks subscribed and stars: 11 of these 30 subscribers wrong, on the training data.
- **One more feature**: (weeks − 6)², the square of the distance from week 6. 2 of 30 wrong.
- **Another model**: a [decision tree](wiki:decision-trees) cuts the weeks into bands by itself.
- **Many such features** let a model overfit. [Regularization](wiki:regularization) holds it back.

> **More detail.**
>
> - It is still logistic regression, with a weight for each feature; only one of the features is bent.
> - In these made-up data, the discount on the first boxes ends after week 6, and many who leave do so soon after. Knowing why is what gives the right feature.
