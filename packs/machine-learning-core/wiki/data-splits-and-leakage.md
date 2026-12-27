+++
title = "Data splits and leakage"
topics = ["Foundations"]
order = 5
+++

![Cranklet's 6 million sold bikes cut by day into a training set of days 1 to 800, a validation set of days 801 to 900 and a test set of days 901 to 1,000, each with its job](visuals/splits-sets.json)

A model's score on the rows it was fitted to says little about new ones. [Cranklet](wiki:ml-foundations#the-marketplace-in-these-lessons) keeps its sold bikes in three sets, cut by day, and each has one job.

- **Training set**: days 1 to 800, 4,800,000 sales. The weights are fitted to it.
- **Validation set**: days 801 to 900, 600,000 sales. It is for choices: which model, which settings.
- **Test set**: days 901 to 1,000, 600,000 sales. It says how good the chosen model is, once, at the end.
- **Why three**: every choice made by looking at a set uses a little of it up. The test set stays unused until the last.

> **More detail.**
>
> - 800, 100 and 100 days are an example. With few examples, a validation set of its own costs too much, and [cross-validation](#cross-validation) is used instead.
> - Why the sets are cut by day, and not at random, is [below](#a-random-split-lets-the-future-in).

## The test set, used again and again

![Fifty versions of a scam check built to guess at random, tried on one test of 100 listings: the best scores 66% in this run, and 50% on 10,000 new listings](visuals/splits-reuse.json)

Each time a score on the test set decides something, the set stops being a test. Try enough versions of a model on one test set and the best of them looks good only by luck.

- **A made-up case**: 50 versions of the scam check, each built to guess at random, so each is right 50% of the time. The test is 100 listings, half of them scams.
- **One version**: 51% on the test.
- **The best of 10**: 62%. **The best of 50**, version 38: 66%. This run is a lucky draw: over 2,000 runs the best of 10 averages about 58% and the best of 50 about 61%.
- **On 10,000 new listings**: 50%. The 66% came from choosing among 50 on a small set, not from the version.

> **More detail.**
>
> - Real versions differ a little, so the effect is smaller, but the same: the more versions are tried, and the smaller the test, the more the best score overstates.
> - Choose on the validation set, and look at the test set once. If you have to look again, the test set has become another validation set: keep a new one for the test.

## Cross-validation

![Five rounds on Cranklet's ten city bikes: each round holds out two bikes and fits the line to the other eight, and the five errors are averaged](visuals/splits-folds.json)

With ten bikes there is no room for a validation set of its own. **Cross-validation** cuts the examples into folds, holds one out in turn, fits to the rest, and averages the scores.

- **Five folds of two bikes**: each bike is held out exactly once.
- **Five scores**, mean absolute error on the two held out: €20.31, €47.22, €56.24, €48.64 and €50.40.
- **Their mean**, €44.56, about €45, is the cross-validation score. It is a score for choosing between models, and the five scores show how much it varies.
- **The line fitted to all ten**: €36 on the same ten bikes. That is kinder, as they are the bikes it was fitted to.

> **More detail.**
>
> - After the choice, the model to use is fitted to all ten bikes, and a test set that was never used says how good it is.
> - The five scores differ a lot: €20 for the fold with the 2 and the 5 year old bikes, €56 for the one with the 4 and the 11 year old. With so few bikes, a fold is noisy.
> - When the positives are rare, as scams are, cut the folds so that each keeps the share of positives of the whole (stratified folds). A fold with no scam at all has no [recall](wiki:classification-metrics#precision-and-recall) to measure.
> - Folds must follow how the model will be used. In scikit-learn, `GroupKFold` keeps a group's rows together, and `TimeSeriesSplit` keeps the order of time.

## A random split lets the future in

![A bike sold once a day for 40 days: a random split puts days around each held-out day in training; a split by date has none after it, as for a model used for 10 days without retraining](visuals/splits-date.json)

Cranklet prices tomorrow's bikes from yesterday's. A random split puts days after a held-out day in training, so the model has seen what the market was doing around it. A split by date does not.

- **A made-up month**: a 5-year-old city bike sold once a day for 40 days, its price drifting with the market.
- **The model**: the mean price of the three training days nearest to a day.
- **Random split**: 10 days held out, neighbours on both sides in training, off by €14.
- **By date**: the last 10 days held out, off by €29: what a model used for 10 days without retraining does.
- **Over 300 such months**: €14 and €25 on average, and the random split scored better in 250 of them. By date, the first day ahead is off by about €18 and the tenth by €33.

> **More detail.**
>
> - The rule behind the prices is assumed: the level drifts by about €12 a day and each sale misses it by about €12. Any feature that tells the day, a promotion or a heatwave works the same way.
> - If nothing in the rows depends on when they happened, a random split is fine. Rows that carry a date usually do depend on it.
> - For a model that is retrained every week, test on the week after its training data, as it will run.

## The same seller on both sides

![48 listings of 12 sellers: a random split gives each held-out listing a neighbour from its own seller, and a split by seller does not](visuals/splits-seller.json)

Rows of one seller look alike. When a seller is in training and in test, a model can score well by knowing the seller, with nothing about scams learned.

- **A made-up sample**: 12 sellers with 4 listings each, half of them scammers, a seller's listings close to its usual photos and words.
- **The model**: copy the label of the nearest training listing.
- **Random split**: right on 10 of 12 held out, each next to its own seller.
- **By seller**: 3 sellers held out, right on 5 of 12, below the 6 of a coin.
- **Over 300 samples**: 90% against 45%.

> **More detail.**
>
> - Split by what must be new at use. Cranklet's scam check judges listings of sellers it may not have seen, so hold out sellers. For a price model by date, hold out days, or both.
> - Duplicates do the same: a bike listed again is a second row of the same bike. Look for them before splitting.

## A feature known only after the answer

![The price model's features and when each exists, and its error with and without the days a bike took to sell](visuals/splits-after.json)

A feature has to exist when the model is asked. One that is only known after the answer, or that the answer changes, makes a score you will not get in use.

- **Days to sell**: a bike priced above the line sits longer before it sells, so the days follow the price.
- **Fitted to 50 bikes, measured on 50 kept aside**: €33 with the age, €10 with the age and the days.
- **In use** the seller has just listed the bike. The days don't exist yet, and the €10 is out of reach.
- **Ask of each feature**: what does it hold at the moment of the prediction, and is it the same value as in the rows?

> **More detail.**
>
> - These bikes are made up: the line ŷ = 640 − 45x with a miss of about €40, and days that follow the price at 0.15 days for each euro.
> - A column filled in by a person after a decision, such as the outcome of a review, leaks a scam check's label in the same way.

## Learned from the training rows only

![60 bikes kept aside: with the seller's average price worked out over all rows the error is €38, from the training rows only €58, for sellers already in training](visuals/splits-fit.json)

What a pipeline learns from data, such as a mean and a spread for scaling, a code for each category, an average per seller or the choice of features, is learned from the training rows, then applied to the rest. Learned from all rows, the rows kept aside are in it.

- **Seller's average price as a feature**: 300 sellers, 3 bikes each, 60 bikes kept aside.
- **Over all 900 bikes**: the average includes the bike's own price. Off by €38.
- **Over the 840 training bikes**: off by €58, the score you will really get for bikes of sellers already in training. A new seller has no average yet.
- **Scaling the age** ([standardising](wiki:features#standardising-features)): with the mean and spread of all 900 bikes instead of the 840, a scaled age moves by less than 0.03. A habit that costs little here, and a lot with an average of the label.

> **More detail.**
>
> - When a seller has no training bike, the average of all training bikes stands in.
> - Keep each step with what it learned, so that the same values are applied to new rows in use.

## A score that is too good

![Five signs of a leak, and the question each one points to](visuals/splits-where.json)

A score far above what you expected is a reason to look before you celebrate. These five signs, each from this lesson, point to a question.

- **One feature gets nearly everything right**: was it known when the model is asked?
- **A random split scores far above one by date**: do later days sit in training?
- **Scores drop when sellers are held out**: is the same seller in both sets?
- **A feature is an average, a count or a scale**: was it worked out on the training rows only?
- **The test score is the best of many tried**: was the test set used to choose?

> **More detail.**
>
> - Look at the features the model leans on most: a leak shows up as one feature that is too useful.
> - Compare the split that looks like use with an easier one: a big gap between the two is a leak, not bad luck.
> - A good score on held-out past data is still a measure on the past. What users do with the model is measured by [an A/B test](wiki:offline-and-online-evaluation).
