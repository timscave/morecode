+++
title = "Features"
topics = ["Foundations"]
order = 4
+++

![A listing's age, kind, wear and photos, and the numbers a model gets from each](visuals/features-row.json)

A model reads numbers. A **feature** is one number, or a short list of them, made from a listing. Some are there already, such as the age. Others must be encoded first. Cranklet's models read each listing as a row of such numbers.

- **A number** (age, photos) can be used as it is, or scaled.
- **A category** (kind, wear) becomes a number or several.
- **A feature must be known** when the model is asked, as a listing's age is. Its final price is not.

> **More detail.**
>
> - Making features is **feature engineering**, and on tables, it often matters more than the choice of model.
> - The rest of this lesson takes each case in turn. Features at serving time are [a later lesson](wiki:training-serving-skew).

## Standardising features

![The ten ages have the mean 5 taken off and are divided by the spread 3.10; a later bike of 8 years gets the same two numbers and becomes 0.97](visuals/features-scale.json)

To **standardise** a number is to take off the mean and divide by the spread, so that it has mean 0 and spread 1. Features then have comparable sizes, and gradient descent runs straight, as [the last lesson](wiki:gradient-descent) showed.

- **The mean and spread** are worked out on the [training rows only](wiki:data-splits-and-leakage#learned-from-the-training-rows-only), then kept.
- **Any other row**, such as a bike that arrives tomorrow, is changed with those same two numbers.
- **The same holds** for the categories an encoder knows and the number that fills a gap.

> **More detail.**
>
> - The spread here is the standard deviation: the square root of the mean squared distance from the mean, 3.10 years.
> - Another way is min-max scaling, to a range such as 0 to 1. One extreme value then squeezes all the others together.

## Categories

![Kind gets a column for each kind, wear gets an ordered number, and a model name with 50,000 values gets an embedding](visuals/features-kinds.json)

A category is not a number. Writing city as 1, road as 2 and kids as 3 would tell a linear model that a road bike is between a city bike and a kids bike. The way to encode it depends on whether it has an order and how many values it has.

- **No order, few values**: one column for each value, a 1 in the column of the row's value and 0 elsewhere.
- **An order**: poor, fair, good, like new as 1, 2, 3, 4.
- **Very many values**: an **embedding**, a short list of numbers learned for each value.

> **More detail.**
>
> - One column for each value is called one-hot encoding. A linear model reads the steps of an ordered number as equal, so it fits only if one grade is about as far as the next.
> - An embedding starts as random numbers, and training moves bikes that sell alike closer. [A later lesson](wiki:tokens-and-embeddings) uses it for words.

## A category with 50,000 values

![Four ways to encode 50,000 bike models: 50,000 columns, 1,000 with an other column, 1,000 hashed buckets, or an embedding of 8 numbers, and what each does with a model not seen in training](visuals/features-many.json)

Cranklet has 50,000 bike models. A column for each makes 300 billion cells for 6 million bikes, 6 million of them a 1. A new model also arrives now and then, one that no training row has.

- **Common models and `other`**: the 999 commonest, and one column for all the rest.
- **Hashing**: each name goes to one of 1,000 buckets, so about 50 models share one.
- **An embedding**: 8 numbers for each model, learned, and one shared row kept for rare and new models.

> **More detail.**
>
> - A new model in an encoder with a column each fails or gives zeros, depending on its setting. In scikit-learn, `OneHotEncoder(handle_unknown="infrequent_if_exist", max_categories=1000)` does the `other` column: 999 commonest and one for the rest, new models included.
> - The numbers 1,000 and 8 are assumed. They are tried, like η, and kept if the score on validation rows improves.

## A missing value

![Eight bikes, two listed without an age: drop their rows, fill in the mean of the other ages 3.5, or fill it in and add a flag column](visuals/features-missing.json)

A listing may lack a value. A model wants a number in every cell, so there are three ways. Which to choose depends on how many rows are missing and on what the gap means.

- **Drop the rows**: simple, but the labels of those rows are lost too.
- **Fill in a number**: the mean of the training rows, 3.5 here. The rows stay, but the filled ages look real.
- **Fill in and flag**: a column says which were filled, so the model can use that.

> **More detail.**
>
> - A missing value can carry meaning. A seller who leaves out the age may be hiding it, and the flag lets a model find that out.
> - The median is another fill. It moves less than the mean when a few values are extreme.

## A skewed amount

![Six sellers' earlier sales, from 0 to 4,000, as they are and as log base 10 of 1 plus sales: the log keeps the small ones apart from each other](visuals/features-skew.json)

Some amounts have a few very large values, as earlier sales do. Standardised as they are, the five small values end up within 0.03 of each other, all near −0.45, and one at +2.2. The logarithm turns each ×10 into the same step.

- **As they are**: seller F has 800 times the sales of seller C, and the five others, standardised, are within 0.03 of each other.
- **As log₁₀(1 + sales)**: the five others run from 0 to 1.61, and F is at 3.60.
- **The 1** is added so that a seller with 0 sales has a log: 0.

> **More detail.**
>
> - Whether the log helps depends on the model and the feature. A tree is not affected by it.
> - The six sales counts are assumed.

## Which models need scaling

![Linear models, nearest neighbors, SVMs and k-means need features on one scale, neural networks do better with it; trees, forests and boosting do not care](visuals/features-models.json)

A model needs scaled features when its steps or its distances add up features. Then a feature with big numbers speaks louder than one with small numbers, whatever it means.

- **Distances** (nearest neighbors, SVMs, k-means): the feature with the larger numbers decides.
- **Descent**: one η must suit every weight. Linear models need scaling, and neural networks train better with it.
- **Trees**: a split compares one feature with a cut, so only the order matters.

> **More detail.**
>
> - A linear regression fitted by its formula gives the same line in other units, so scaling changes nothing there. With an L1 or L2 penalty on the weights ([regularization](wiki:regularization)) it does: the penalty reads their size, which depends on units.
> - Scaling the label is not usually needed, but a model fitted by descent may need it when the label's numbers are very large or very small.
