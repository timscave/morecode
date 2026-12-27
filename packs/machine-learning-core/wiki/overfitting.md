+++
title = "Overfitting, bias and variance"
topics = ["Foundations"]
order = 6
+++

![Twelve road bikes, fitted by a straight line, a curve of degree 3 and a curve of degree 9; twelve new bikes, inside the same ages, show which was too stiff and which learned its twelve](visuals/overfit-fits.json)

A model **overfits** when it learns its training examples, noise included, and does worse on new ones. [Cranklet](wiki:ml-foundations#the-marketplace-in-these-lessons)'s price model overfits once its curve is freer than twelve bikes allow. Too little freedom is **underfitting**.

- **Too stiff**: a straight line is off by €48 on the twelve bikes it was fitted to, and by €51 on twelve new ones: both high.
- **Too loose**: a curve of degree 9, with 10 weights for 12 bikes, is off by €10 on its own twelve and by €50 on the new ones, which lie inside their ages. About the line's error, and worse than degree 3.
- **About right**: a curve of degree 3, with 4 weights, gets €26 and €33.
- **A typical draw**: the new bikes are between the youngest and the oldest of the twelve, and each of these numbers is within the middle half of over 800 such draws.
- **Why new bikes**: the error on the bikes a model was fitted to says what it has seen, not how it will do.

> **More detail.**
>
> - These road bikes are made up: the price follows 100 + 520 × 0.7 to the power of the age, plus a random miss of about €30 on each bike. The error is the RMSE of [linear regression](wiki:linear-regression#how-good-the-line-is), in euros.
> - A curve of degree 3 is still linear regression, with x, x² and x³ as three [features](wiki:features). How new bikes are kept aside is in [the lesson before](wiki:data-splits-and-leakage).
> - The degree is a choice made before fitting, not a weight. Penalties on the weights are in [Regularization](wiki:regularization#the-loss-with-its-penalty).

## Training and validation error as the model grows

![Curves of degree 1 to 9: the training error only falls, and the validation error is lowest at degree 3](visuals/overfit-grow.json)

Make the model bigger and its error on the bikes it was fitted to falls at every step. Its error on bikes it has not seen, the **validation error**, falls and then rises. The size to keep is where the second one is lowest.

- **Training error**: €47 for a straight line, €28 at degree 2, €10 at degree 9.
- **Validation error**: €52, €36, then lowest at degree 3, €35, and €125 at degree 9, mostly from the few new bikes younger or older than any of the twelve.
- **The floor**: every price is off its rule by about €30, so no curve is expected to do better than that on new bikes.
- **Each point is typical**: the median of 100 sets of twelve bikes, measured on 2,000 new ones.

> **More detail.**
>
> - A curve of degree 9 has 10 weights, nearly as many as the 12 bikes. With bikes of different ages, a curve of degree 11, with 12 weights, passes through all 12, so its training error is 0.
> - A training error below €30 is no cause for joy: a curve bends towards the noise of the very bikes it is fitted to.
> - The 2,000 new bikes are 1 to 12 years old, so a few are younger or older than every bike of a set, and a curve of degree 9 is far off there. Measured only on new bikes of 2 to 11 years, the medians are €44, €33 and €44 for degrees 1, 3 and 9.
> - Choosing the size by the validation error uses up that data a little. A test set that was never used to choose measures the choice ([Data splits and leakage](wiki:data-splits-and-leakage)).

## Bias and variance

![The same method fitted to 200 sets of twelve bikes: a straight line's fits all miss the bend, and a curve of degree 9 gives fits that differ wildly](visuals/overfit-bias-variance.json)

Fit one method to many different sets of twelve bikes and the fits differ. **Bias** is how far their average is from the rule. **Variance** is how much they differ from one another. Both belong to the method, not to one model.

$$
\text{expected squared error} = \text{bias}^2 + \text{variance} + \text{noise}^2
$$

Here the error is on a new bike of one age, bias is the average fit minus the rule, variance the mean squared gap of a fit from that average, and noise the €30 miss of any one price.

- **A straight line**, at 2 years: the rule says €355 and the fits average €309, a bias of −€46. They differ by €17, so the variance is small.
- **A curve of degree 9**, at 2 years: the fits average €350, a bias of −€5. They differ by €116.
- **Too stiff** means high bias. **Too loose** means high variance.

> **More detail.**
>
> - At 2 years, in euros squared: the line has 2,100 (bias²) + 290 (variance) + 900 (noise²), and the curve has 25 + 13,500 + 900.
> - In practice there is one set of bikes, not 200, so bias and variance are not measured like this. Their effects show in the training and validation errors, as in the next picture.
> - Many more bikes make the fits of a method differ less: the variance falls, and the bias does not.

## What more data can fix

![Training and validation error as the bikes to fit grow from 12 to 200: the line stays near €50; the curve's gap closes from €10 and €125 to €29 and €31](visuals/overfit-learning.json)

A **learning curve** gives the training and validation error as the examples to fit grow. Its two lines say whether more examples would help.

- **A straight line**: €47 on training and €52 on validation with 12 bikes, €50 and €51 with 200. The two are close and stay at €50: a line fitted to more bikes is nearly the same line.
- **A curve of degree 9**: €10 and €125 with 12 bikes, a gap of €115, on the same 2,000 new bikes as above. With 100 bikes €28 and €31, and the gap is closed.
- **A wide gap** is variance, which more examples can shrink. **Two close, high lines** are bias, which more examples do not remove.

> **More detail.**
>
> - Each size is the median of 100 sets, measured on 2,000 new bikes. The training error of the curve rises with the size, because there are more bikes for it to miss.
> - The floor is the same €30 as before: both errors end near it only for a curve that is not too stiff.

## What to try, in order

![A table of the validation error of a straight line and of a curve of degree 9: with 100 bikes instead of 12, and with a curve of degree 3](visuals/overfit-fix.json)

Read the two errors first, then change the cheapest thing that fits what they say.

- **Both errors high and close, so too stiff:** look for a feature that is missing, then a more flexible model: a curve of degree 3 for the line, €52 to €35.
- **Training error far under validation, so too loose:** more examples first, if you can get them: 12 bikes to 100 takes the curve from €125 to €31.
- **Then**: a simpler model, such as degree 3 for the curve, €35, or a penalty on the weights.
- **Stop early** for a model trained in [steps](wiki:gradient-descent), at the lowest validation error ([early stopping](wiki:regularization#early-stopping)).

> **More detail.**
>
> - The numbers are medians of 100 sets, measured on 2,000 new bikes. 100 bikes cost more than a change of degree, which is why they come after a look at the errors.
> - A penalty on the weights, and [early stopping](wiki:regularization#early-stopping), are in [Regularization](wiki:regularization).

## Past the classic picture

![A price model with 1 to 200 weights, fitted to 20 listings: the validation error falls to €72 at 6, peaks at €372 at 20, and falls again to €120 at 50](visuals/overfit-descent.json)

The classic picture ends where a model has as many weights as examples. Some models, very large networks among them, are trained far past that point, and there the validation error can fall a second time. This is **double descent**.

- **Up to 19 weights**: the validation error is lowest at 6, €72.
- **At 20 weights**, as many as there are listings: it peaks at €372, and the training error reaches 0.
- **Past 20**: the weights of the smallest size that still fit every listing. The validation error falls to €120 at 50 and then rises slowly, €131 at 200.
- **The first minimum still counts**: here the second descent ends above the first best, €120 against €72.

> **More detail.**
>
> - The toy is assumed: each of 20 listings is described by 200 numbers, say from its photos and text, the first mattering most, and the price model uses the first p of them. It is linear, not a network.
> - Two papers show it in practice: "Reconciling modern machine-learning practice and the classical bias–variance trade-off" and "Deep double descent: where bigger models and more data hurt".
> - You still choose by the validation error. A model past the peak is no excuse to skip a held-out set.
