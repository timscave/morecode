+++
title = "ML in production"
topics = ["ML in production"]
overview = "Where labels come from, how a model is proved with users, and how it is served and kept up to date"
+++

![A renter on Borrowbench meets the search ranking and the rental check, and a bad rental, known weeks later, becomes a label the check learns from](visuals/mlprod-map.json)

A course gives you clean labels and one score. At work you find the labels, prove that the score matters to users, and keep the model right while the world around it changes.

- **The data**: where the labels come from, and what they leave out.
- **The proof**: an offline test on past data, then an A/B test with users.
- **The running model**: answers within a time limit, watched, and trained again.

> **More detail.**
>
> - In an interview this is the second half of most designs: once the model is chosen, how do you get its labels, show it works, serve it, and know when it stops working.
> - Pipelines, queues and the feature store are taught in System design and Data engineering, such as [a log of events](wiki:logs-and-kafka) and [the feature store](wiki:design-feature-store). These lessons link to them.

## The tool rental in these lessons

![Borrowbench's numbers: 10,400 rental requests a day, 400 of them declined, 10,000 rentals, and 10 bad rentals a day](visuals/mlprod-borrowbench.json)

**Borrowbench** is a made-up platform where people rent tools from their neighbours. Its numbers are assumptions, chosen so that you can work everything out in your head.

- **The rental check**: when a renter taps Book, a model has 50 ms to approve or decline.
- **A bad rental**: the tool is kept, or comes back broken by misuse, as the claims team rules: 1 in 1,000.
- **The search ranking**: puts the tools near a renter in order. 1 renter in 10 who searches books.

> **More detail.**
>
> - Owners claim up to 28 days after a tool comes back: 50 claims a day, of which the claims team upholds 10.
> - 500,000 different renters search in a week. 1 in 10 books, and each of those about 1.4 times: 70,000 rentals a week.
> - The world changes under the models: garden tools in spring, a new city, a new trick to keep a tool.

## The lessons of ML in production

- [Training data and labels](wiki:training-data-and-labels): where labels come from, why they disagree, come late or are missing, and what a rare class does to them.
- [Offline tests and A/B tests](wiki:offline-and-online-evaluation): why a model better on old data can lose with users, and how to run a test that can be trusted.
- [Training-serving skew](wiki:training-serving-skew): how a feature worked out two ways makes a model worse with no error, and how to find it and prevent it.
- [Serving models](wiki:model-serving): where a model runs, a request's time budget, batching, two-stage ranking, smaller models, and what to do when the model is late.
- [Monitoring and drift](wiki:monitoring-and-drift): the three things that change, PSI and how far it moves with nothing changed, what many rows find, claims that come late, a change of units, and what to page.
- [Retraining and rollout](wiki:retraining-and-rollout): model versions, checks, shadow and canary, how long a canary needs, going back, when to retrain, and a model that learns from what it showed.
