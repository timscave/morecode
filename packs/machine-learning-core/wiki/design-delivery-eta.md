+++
title = "Design delivery time estimates"
topics = ["Case studies"]
order = 2
+++

![Nora's order on Spoonrun: 27 minutes on the list, 17 to 31 at checkout, then 19:30 when the kitchen is late, 19:27 once the courier has it, and delivered at 19:27](visuals/eta-order.json)

**Spoonrun** is a made-up food delivery app in Bristol and Porto, with 30,000 and 20,000 orders a day. It shows a time on the list of restaurants, a range at checkout, and a time updated on the way. Its numbers are assumptions.

## Problem framing

![The promise before the order and the update on the way: what each knows, and what a wrong one costs](visuals/eta-two.json)

Two estimates, from what is known at two moments. Ask which is meant, and offer both.

- **The promise**: minutes from paying to the door, from what is known before the order.
- **The update**: the time left, after each event of the order.
- **Out of scope**: choosing the courier, a design of its own.

> **More detail.**
>
> - Ask what the time is for. Here customers read it, and the courier dispatch reads it too, to send a courier when the food will be ready.

## Metrics

![Week 5: the middle time is 4.9 minutes off on average, 25.5% of orders come after the list's time, and 80.1% land inside the range](visuals/eta-measures.json)

An average error doesn't say how often a customer waits past the time they were told.

- **Off by, on average** (MAE): 4.9 minutes on week 5, which trained nothing.
- **After the list's time**: 25.5% of orders, as meant: 3 in 4 should beat it.
- **Inside the range**: 80.1%, for a range meant to hold 80 in 100.
- **Once it is used**: orders, refunds for late food, and couriers' waits at kitchens.

> **More detail.**
>
> - The pictures use a sample of 1 order in 100: 500 a day, 14,000 in weeks 1 to 4, 3,500 in week 5. How long each stage takes is made up.
> - Measure by hour and by city too: an average over all orders hides where it fails.

## Data and features

![Five orders of a Friday: Nora 25 minutes, Omar 36 by the courier's GPS, Ines cancelled after 42, Tom refused by the kitchen](visuals/eta-labels.json)

The label is the minutes from paying to the door. Decide when its clock starts and stops.

- **Start** at payment, when the promise is made.
- **Stop** at the courier's tap at the door, checked against the GPS.
- **Cancelled after 42 minutes**: no label of 42, and dropping it loses the slowest orders. Keep it as "over 42".
- **A refused order** never started, and belongs to another model.

> **More detail.**
>
> - Each stage has a label of its own too: the kitchen's from paying to "ready", the courier's wait to pick-up, the road to the door.
> - Store each feature as it was when the promise was made, as in [training-serving skew](wiki:training-serving-skew#joined-as-it-is-today). The kitchen's queue changes by the minute.

## Model

![Week 5, minutes off on average: one time for each city 6.9, a rule from the map 5.9, a linear model on eight features 4.9](visuals/eta-model.json)

Start with one time for each city, then a rule, then a model: each fitted on weeks 1 to 4, measured on week 5.

- **One time a city**: the median of its past orders, 6.9 minutes off.
- **A rule**: the map's road time and 15 minutes, 5.9. It doesn't see a busy kitchen.
- **A [linear model](wiki:linear-regression)** on distance, queue, hour, city, rain and match nights: 4.9.
- **Next**: [boosted trees](wiki:gradient-boosting#boosted-trees-on-tables) with a quantile loss, for mixes nobody wrote down.

> **More detail.**
>
> - Over 100 seeds, each with its own weeks, the median errors are 6.84, 5.87 and 4.95 minutes. Seed 26 is shown.
> - Uber's DeepETA post describes a model that predicts the error of a routing engine's time, with a loss that can weigh late against early (2022).

## Serving and monitoring

![Nora's estimate through her order: 27 before it, 28 when the kitchen is late, 25 once picked up; it arrives at 24.6](visuals/eta-updates.json)

The promise runs for every restaurant on a list, so it must be cheap; an update runs on each event of one order.

- **Promise**: from fresh features, such as each kitchen's queue, in a [store read online](wiki:design-feature-store).
- **Update**: from the stages left; after pick-up, only the road.
- **[Watched](wiki:monitoring-and-drift) daily**: the range's coverage by city and hour, and the share later than the list.
- **[Trained again](wiki:retraining-and-rollout#when-to-train-again) each week**, on orders whose labels are in.

> **More detail.**
>
> - Nora's updates come from the stages still to come: the courier's wait and the road, 13.0 minutes for 3 in 4 such orders, then the road alone, 8.0.
> - An update that jumps back and forth worries more than one a minute off. Change the shown time only when it moves by more than a minute or two.

## Deep dives

### Late is worse than early

![The average loss of ten past deliveries for each time shown, when a minute late costs three early: lowest at 27, their eighth](visuals/eta-pinball.json)

A late minute costs more than an early one: a cold meal, a refund. With a loss that says so, the best time is a percentile, not the mean.

- **Ten past deliveries like Nora's**, from 17 to 36 minutes. A late minute counts three early ones.
- **Shown 27**, the eighth: an average loss of 7.8, the lowest of these. The mean, 24, gives 8.8.
- **Why the eighth**: a minute later costs 1 for each delivery already early and saves 3 for each late one. That pays until 3 in 4 are early.

$$
τ = \frac{3}{3 + 1} = 0.75
$$

Here τ is the share that should arrive by the time shown: the late cost over both costs. This loss is the **pinball loss**, and its best answer the 75th percentile.

### One model, or one for each stage

![For Nora's kind of order, 9 in 10 kitchens are within 17.6 minutes, couriers 9.3, roads 8.7: 35.6 together, while 9 in 10 whole orders are within 31.3](visuals/eta-stages.json)

Stages make updates easy: once the food is ready, two remain. A promise should not add up the stages' high percentiles, as they are rarely all slow at once.

- **The three stages' 90th percentiles** add up to 35.6 minutes.
- **The whole order's** is 31.3, so a promise from the sum is 4.3 minutes too long.
- **So**: one model for the whole promise, and stage models for updates.

### A range, and not a single number

![Week 5: one range for every order holds 71.5 in 100 at dinner and 74.6 in Porto; a range for each city, hour and weather holds about 80 in each](visuals/eta-coverage.json)

A range from the 10th to the 90th percentile should hold 80 orders in 100. Check it on later days, by hour and city.

- **One range for all**: 78.9 in 100 overall, but 71.5 at dinner, when couriers are scarce.
- **One for each city, hour and weather**, fitted on the training weeks: 79.9 at dinner, 80.5 in Porto.

### Rain, a football night and a new city

![Without the feature, rain and a match night hold about 68 orders in 100, with it about 81; Bologna on Bristol's range holds 55.6, on a wide one 93.3](visuals/eta-rain.json)

Give the model what makes a day unusual, and plan for a city with no past.

- **Rain**: 68.3 in 100 inside without the feature, 80.8 with it.
- **A match night in Porto**: 67.3 without, 80.9 with.
- **Bologna, new**: on Bristol's model its orders are 6.6 minutes late on average, and 55.6 in 100 are in the range.
- **A wider range** holds 93.3 in 100 until Bologna's own orders train the model.

### What the estimate changes

![A test of a new estimate measures orders, late deliveries and refunds, and couriers' waits, split by city and half-hour](visuals/eta-test.json)

The time shown changes what people order and when couriers are sent. An [A/B test](wiki:offline-and-online-evaluation) counts both.

- **Shorter times sell more** and are late more often: measure orders and refunds together.
- **Couriers are shared**: split by city and half-hour, [not by customer](wiki:offline-and-online-evaluation#when-renters-affect-each-other).

### The whole design

![The whole design: a promise model with fresh features for the list, update models fed by order events, and delivered orders that train both each week](visuals/eta-design.json)

A promise at a chosen percentile, a range checked where it fails, and updates by stage.

> **More detail.**
>
> - **What to say in order**: the two estimates, the label's start and stop, late against early, a percentile and not the mean, a range checked by hour and city, stages for updates, unusual days, and a test of the whole market.
> - **Expect a follow-up on a restaurant that is often late**: its own past is a feature, as is its queue.
> - **Expect a follow-up on orders with two restaurants**: the later of two kitchens decides, a maximum and not a sum.
