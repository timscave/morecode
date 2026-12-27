+++
title = "Learning from data"
topics = ["Foundations"]
order = 1
+++

![A rule flags listings priced under 40% of the usual; a month later scams ask 60 to 70% from new sellers, which the rule misses and a model fitted to checked listings flags](visuals/learn-rule.json)

A model finds a rule in examples, not by hand. [Cranklet](wiki:ml-foundations#the-marketplace-in-these-lessons), our example marketplace, wants to flag scams. A listing has its price as a share of the usual, and the days since its seller joined. A hand rule flags under 40%.

- **A rule** stays as written: when scams ask 60 to 70% of the usual price, it flags none.
- **A model** is fitted to checked listings, and fitted again when there are new ones.
- **A new kind of scam** is flagged once some listings of it have been checked by a person.

> **More detail.**
>
> - The model here is as small as it gets, a [logistic regression](wiki:logistic-regression) on two numbers, each [scaled](wiki:features#standardising-features), fitted by [descent](wiki:gradient-descent). A real scam check reads much more: the text, the photos, the seller's history.
> - Its flags on the listings it was fitted to are a poor test. The last step uses listings it had not seen, and it misses the one kind it has no example of: an old account that was hacked.
> - A rule is still the better tool where it is exact ([below](#when-a-model-is-the-wrong-tool)).

## Three kinds of learning

![Supervised learning is given examples with their answers, unsupervised learning examples with none, and reinforcement learning no answers, only a reward after each try](visuals/learn-kinds.json)

What a learner is given decides its kind. Most of this subject is the first kind: Cranklet's price model learns from bikes that sold, each with the price it sold for.

- **Supervised**: examples with the answer, the **label**. It learns to answer for new ones.
- **Unsupervised**: examples with no answer. It finds structure, such as groups of alike listings.
- **Reinforcement**: no answers, only a reward after each try. It learns what to try.

> **More detail.**
>
> - A number as the label, such as a price, is **regression**. A yes or no, such as scam or not, is **classification**.
> - Some models are given a few labels and many rows without one. That is called semi-supervised learning.
> - Reinforcement learning also trains parts of some language models: [learning from preferences](wiki:fine-tuning#what-each-method-needs).

## A table of examples

![Five sold bikes as rows, with their age and photos as features and the price as the label, and a sixth row with a question mark to predict](visuals/learn-table.json)

A model learns from a table with one row for each example. The **features** are the columns it may use, the **label** is the one it must learn to give. The bike to predict is a row whose label is empty.

- **One row for each thing you predict**: a price for each listing means a row for each listing.
- **Features are known when you predict**: a bike's age is, its final price is not.
- **The label** comes from what happened: the price a bike sold for.

> **More detail.**
>
> - Other names for the same things: input, attribute and predictor for a feature; target and output for a label.
> - The photos column is assumed. A later lesson turns a row into the numbers a model reads ([features](wiki:features)).

## From a question to an action

![Twenty thousand listings a day get a score from the scam check, the 500 highest wait for a person, and the other 19,500 go live](visuals/learn-action.json)

A business question is not yet a prediction. "Keep scams off Cranklet" becomes "a score for each new listing", and the score matters only because something is done with it.

- **The question**: which 500 of 20,000 new listings should a person check today?
- **The prediction**: a score for each listing, learned from listings people checked before.
- **The action**: the 500 highest wait for a person; the rest go live.

> **More detail.**
>
> - The 500 is an assumption. It comes from what people can check in a day, not from the model.
> - What a person finds becomes a label, so the checked listings are new examples for the next model.

## When a model is the wrong tool

![Three questions on Cranklet: a typo in a price, which a rule decides; the price of a bike nobody sold yet; and views that nobody acts on](visuals/learn-when-not.json)

A model costs data, training, running and watching. It is worth that only where nothing simpler works.

- **A rule is exact**: a price under €5 is a typo, and a rule says so every time.
- **No examples**: with 0 cargo e-bikes sold, a price model has nothing to learn from.
- **Nobody acts**: a prediction that changes no decision costs time and changes nothing.

> **More detail.**
>
> - A rule may also come first: it is a baseline, and its flags can be examples for a model later.
> - Few examples is not none: a model fitted to a handful of rows can still be wrong in ways you cannot see.

## A baseline first

![Two guesses that need no learning: the average price is off by €120 on ten bikes, always saying not a scam is right on 99.5% of listings and finds none](visuals/learn-baseline.json)

Before a model, try a guess that needs no learning: the average for a number, the most common answer for a class. A model is worth its cost only if it beats that guess on what matters.

- **Price**: always €415 is off by €120 on average on the ten bikes. The line of [linear regression](wiki:linear-regression) is off by €36 on the same bikes, which it was fitted to.
- **Scam check**: always `not a scam` is right on 19,900 of 20,000 listings, 99.5%, and finds 0 of 100 scams.
- **So** "right" says little when the yeses are rare. [Classification metrics](wiki:classification-metrics) measure such a check better.

> **More detail.**
>
> - The baseline is measured on the same rows as the model, with the same measure.
> - A baseline can be a rule: last month's price for the same kind of bike is another.
