+++
title = "Foundations"
topics = ["Foundations"]
overview = "How a model learns from examples, and how to tell whether it learned well"
+++

![A bike listed on Cranklet gets a price from one model and a check from another, and once sold it becomes an example they learn from](visuals/ml-map.json)

Machine learning finds a rule in examples, where you would otherwise write the rule by hand. The model is fitted to past cases, then gives an answer for new ones.

- **Models trained on a company's own data**: a price, a yes or no, a ranking.
- **Applications built on language models**: a model trained elsewhere, given text and tools.
- **Around both**: the data, the measures, and what happens once a model is in use.

> **More detail.**
>
> - In an interview you turn a problem into one a model can learn, say how you would measure it, and explain how it is trained, served and watched.
> - Foundations is about the words and the first model. The topics after it take one family of models or one stage of the work each.
> - The lessons name libraries such as scikit-learn and PyTorch as examples. You can follow every one of them without having used any.
> - A formula comes after its picture, with each letter in words. The letters mean the same on every page: x a feature, y a label, ŷ a prediction, w a weight, b a bias and η the learning rate.

## The marketplace in these lessons

![Cranklet's numbers: 20,000 listings and 6,000 sales a day, and 6 million sold bikes kept](visuals/ml-cranklet.json)

**Cranklet** is a made-up marketplace for second-hand bikes. Its numbers are assumptions, chosen so that you can work everything out in your head.

- **A listing** is one bike for sale: its kind, its age, its photos and the seller's text.
- **A sale** is a listing that sold, with the price paid. It is one example for the price model.
- **A scam** is a listing of a bike that isn't there to sell: 1 listing in 200.

> **More detail.**
>
> - 20,000 listings a day, of which 3 in 10 sell, make 6,000 sales a day. 1,000 days of them are 6 million.
> - 1 in 200 of 20,000 is 100 scam listings a day. Few yeses among many noes make a model hard to measure, as [a later lesson shows](wiki:classification-metrics#what-many-harmless-listings-change).
> - Cranklet uses two models. One suggests a price when a seller lists a bike, and one decides whether a listing waits for a person to look at it.

## The lessons of Foundations

- [Learning from data](wiki:learning-from-data): what a model learns from, the kinds of learning, a table of examples, and when not to use one.
- [Linear regression](wiki:linear-regression): a price from a straight line, the loss that picks the line, and how to say how good it is.
- [Gradient descent](wiki:gradient-descent): fitting in small steps, the learning rate, batches, and why features on one scale help.
- [Features](wiki:features): the numbers a model gets: scaling, categories, missing values and skewed amounts.
- [Data splits and leakage](wiki:data-splits-and-leakage): training, validation and test sets, cross-validation, and what leaks when a split or a feature is wrong.
- [Overfitting, bias and variance](wiki:overfitting): a model that learned its examples, and what to try for too little freedom and for too much.
- [Precision, recall and thresholds](wiki:classification-metrics): the confusion matrix, the measures that rare positives need, and choosing a threshold.
