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

- **Off by, on average** (MAE), for the middle time, on week 5, which trained nothing.
- **After the list's time**: about 1 order in 4, as meant.
- **Inside the range**: about 80 in 100, as meant.
- **Once it is used**: orders, refunds, and couriers' waits at kitchens.

> **More detail.**
>
> - The pictures use a sample of 1 order in 100: 500 a day, 14,000 in weeks 1 to 4, 3,500 in week 5. How long each stage takes is made up.
> - The list's time is a 75th percentile, so its own score is the pinball loss and the share after it. The MAE scores the middle only.
> - Measure by hour and by city too: an average over all orders hides where it fails.

## Data and features

![Five orders of a Friday: Nora 25 minutes, Omar 36 by the courier's GPS, Ines cancelled after 42, Tom refused by the kitchen](visuals/eta-labels.json)

The label is the minutes from paying to the door. Decide when its clock starts and stops.

- **Start** at payment, when the promise is made.
- **Stop** at the courier's tap at the door, checked against the GPS.
- **Cancelled after 42 minutes**: it would have taken more than 42, so with the pinball loss it is late for any time shown under 42.
- **A refused order** never started, and belongs to another model.

> **More detail.**
>
> - Dropping orders cancelled for being slow loses the slowest orders. Drop a cancel that has nothing to do with the wait: a wrong address, a change of mind at minute 3.
> - Store each feature as it was when the promise was made, as in [training-serving skew](wiki:training-serving-skew#joined-as-it-is-today). The kitchen's queue changes by the minute.

## Model

![Week 5, minutes off on average: one time for each city 6.9, a rule from the map 5.9, a linear model on eight features 4.9](visuals/eta-model.json)

All are fitted on weeks 1 to 4 and measured on week 5.

- **One time a city**: the median of its past orders.
- **A rule**: the map's road time and 15 minutes. It doesn't see a busy kitchen.
- **A [linear model](wiki:linear-regression)** on distance, queue, hour, city, rain and match nights: a middle time.
- **The time shown** is that middle plus the 75th percentile of its misses on the training weeks, by city, hour and weather. The range takes the 10th and 90th.
- **Scored as it is used**, a late minute counting 3: on week 5, 8.8 minutes a delivery for the time shown, 9.9 for the middle.

> **More detail.**
>
> - Over 100 seeds, each with its own weeks, the median errors are 6.84, 5.87 and 4.95 minutes. Seed 26 is shown.
> - Next: [boosted trees](wiki:gradient-boosting#boosted-trees-on-tables) that predict the miss of the map's time, with a quantile loss. Uber's DeepETA post describes a model that predicts the error of a routing engine's time, with a loss that can weigh late against early (2022).

## Serving and monitoring

![Nora's estimate through her order: 27 before it, 28 when the kitchen is late, 25 once picked up; it arrives at 24.6](visuals/eta-updates.json)

The promise runs for every restaurant on a list, so it must be cheap.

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

A late minute costs more than an early one, three times here: a cold meal, a refund. With a loss that says so, the best time is a percentile.

- **Ten past deliveries like Nora's**, 17 to 36 minutes: the lowest average loss is at 27, the eighth, and the mean, 24, does worse.
- **Why the eighth**: a minute later costs 1 for each delivery already early and saves 3 for each late one. That pays until 3 in 4 are early.

$$
τ = \frac{3}{3 + 1} = 0.75
$$

Here τ, the late cost over both costs, is the share that should arrive by the time shown: the **pinball loss** is lowest at that percentile.

### One model, or one for each stage

![For Nora's kind of order, drawn with independent stages: 9 in 10 kitchens are within 17.6 minutes, couriers 9.3, roads 8.7, 35.6 together, while 9 in 10 whole orders are within 31.3](visuals/eta-stages.json)

Stages make updates easy. Don't add their 90th percentiles for the range's top: the three vary independently here, so they are rarely all slow at once. When they move together, the gap shrinks.

- **So**: one model for the whole promise and range, and stage models for updates.

> **More detail.**
>
> - At the 75th percentile, the promise, the gap is smaller: 14.6 + 5.5 + 8.0 = 28.1 minutes, against 26.9 for whole orders.

### A range, and not a single number

![Week 5: one range for every order holds 71.5 in 100 at dinner and 74.6 in Porto; a range for each city, hour and weather holds about 80 in each](visuals/eta-coverage.json)

A 10th to 90th percentile range should hold 80 orders in 100: check it on later days, by hour and city.

- **One range for all** holds 79 in 100 overall, but 72 at dinner.
- **One for each city, hour and weather** holds 80 at dinner.

### Rain, a football night and a new city

![Without the feature, rain and a match night hold about 68 orders in 100, with it about 81; Bologna on Bristol's range holds 55.6, on a wide one 93.3](visuals/eta-rain.json)

Give the model what makes a day unusual, and plan for a city with no past.

- **Rain** and a **match night in Porto**: about 7 in 10 in the range without the feature, 8 in 10 with it.
- **Bologna, new**: Bristol's model is 6.6 minutes too short on average, and 55.6 in 100 orders are in its range.
- **A 2nd to 98th range**, meant for 96 in 100, holds 93.3 until Bologna's own orders train the model.

> **More detail.**
>
> - Over 100 seeds the middle result is about 69 to 80 in 100 for rain, and 68 to 79 for a match night; its 110 orders make the second noisy. Bologna's is 57 in Bristol's range, and 92 in the wide one.

### What the estimate changes

![A test of a new estimate measures orders, late deliveries and refunds, and couriers' waits, split by city and half-hour](visuals/eta-test.json)

The time shown changes what people order and when couriers are sent. An [A/B test](wiki:offline-and-online-evaluation) counts both.

- **Shorter times sell more** and are late more often: measure orders and refunds together.
- **Couriers are shared**: split by city and half-hour, [not by customer](wiki:offline-and-online-evaluation#when-renters-affect-each-other).
- **It shapes the next labels**, as it moves when couriers leave: log the time shown with each order.

### The whole design

![The whole design: a promise model with fresh features for the list, update models fed by order events, and delivered orders that train both each week](visuals/eta-design.json)

A promise at a chosen percentile, a range checked where it fails, and updates by stage.

> **More detail.**
>
> - **What to say in order**: the two estimates, the label's start and stop, late against early, a percentile and not the mean, a range checked by hour and city, stages for updates, unusual days, and a test of the whole market.
> - **Expect a follow-up on a restaurant that is often late**: its own past is a feature, as is its queue.
> - **Expect a follow-up on orders with two restaurants**: the later of two kitchens decides, a maximum and not a sum.
