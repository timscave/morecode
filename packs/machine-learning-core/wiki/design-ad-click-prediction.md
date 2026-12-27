+++
title = "Design ad click prediction"
topics = ["Case studies"]
order = 4
+++

![A reader opens a recipe at 12:30; Bidnook finds 25 ads, the model gives each a chance of a click, and the spice box wins the auction at €0.45 a click](visuals/adclick-request.json)

**Bidnook** is a made-up ad network: 200 million ads a day on 30,000 sites and apps, paid for each click. About 1 view in 100 is clicked. Its numbers are assumptions.

## Problem framing

![What to ask about Bidnook's click model, and three things to leave out](visuals/adclick-scope.json)

Ask how the chance is used: here it sets who wins and what is paid.

- **The prediction**: the chance this reader clicks this ad, here, now.
- **The decision**: the auction's, from bid × chance.
- **Out of scope**: counting clicks for bills, setting bids, reviewing ads.

> **More detail.**
>
> - The auction is assumed: one place on a page, a second price paid per click. Ask which one is used. In a first-price auction the winner pays its bid whatever the chance, so the chances set only the order.
> - Counting the clicks for the bills is [an ad click counter](wiki:design-ad-click-counter), a design of its own. Here clicks are labels.

## Metrics

![On day 8 a constant 0.98 in 100 and the model are both right on 99.03% of views; their log losses are 0.0544 and 0.0517](visuals/adclick-accuracy.json)

At 1 click in 100, always saying no click is right 99% of the time. Score the chances.

- **[Log loss](wiki:logistic-regression#log-loss)** on a later day, over a constant guess's at the training rate: 0.0517 ÷ 0.0544 = 0.950.
- **[Calibration](wiki:classification-metrics#calibration)**: expected over real clicks, overall and by ad, page and position.
- **Once used**: revenue and clicks for 1,000 views, in an [A/B test](wiki:offline-and-online-evaluation).

> **More detail.**
>
> - The AUC only ranks the views: it is the same if every chance doubles, while a floor price for 1,000 views would then let through ads it should stop.
> - The ratio to the constant guess compares days with different click rates. A few percent lower is a large gain here.

## Data and features

![Assumed: a click is known within minutes; purchases 40 in 100 within a day, 75 within 7 and 95 within 30](visuals/adclick-late.json)

One row is one view, 200 million a day. Clicks come in seconds, purchases in days.

- **The ad**: its id, campaign, advertiser, text words.
- **The page**: its id, kind and words, the place's position, the device.
- **The reader**: topics read in the last 30 days.
- **The label**: a click within 10 minutes; later ones count as none. Only 56 in 100 of last week's purchases are in (assumed), so a purchase model says too few.

> **More detail.**
>
> - Store the features with the view as they were (see [training-serving skew](wiki:training-serving-skew#joined-as-it-is-today)), and wait as long as the label needs, as in [labels that come late](wiki:training-data-and-labels#labels-that-come-late).
> - **Personal data** (assumed): a reader's topics are kept 30 days, with no name. A reader can switch personal ads off; the model then sees only the page, the place and the device.

## Model

![On day 8, log loss over the constant guess's: a weight for each ad, page, device and position 0.963, with each ad on each kind of page 0.950](visuals/adclick-models.json)

First, a [logistic regression](wiki:logistic-regression): one weight for each value, fast on billions of rows.

- **Trained** on days 1 to 6 with log loss, on every click and 1 in 10 views without one; scored on day 8.
- **Crosses** add a weight for each ad on each kind of page: a cookware ad on a recipe.

> **More detail.**
>
> - Next, a network with an embedding for each value, or [boosted trees](wiki:gradient-boosting#boosted-trees-on-tables), kept if better on a later day.
> - The views are made up: 100 ads, 8 kinds of page, 2 million a day. The model is really trained on them. The made-up rule gives an ad on a page it fits +0.8, so the crosses show what a cross can do, not that it will on real logs.
> - Over 20 other draws, the ratios stay at 0.961 to 0.963 and 0.947 to 0.951.
> - Facebook's paper of 2014 on predicting ad clicks uses the same idea, log loss over that of always saying the average rate, which it calls normalized entropy.

## Serving and monitoring

![Bidnook's 100 ms: 40 of network, 15 for targeting, 15 for features, 10 for the model, 10 for the auction and the log, and 10 to spare](visuals/adclick-budget.json)

At the peak, 4,000 pages a second with 25 ads each: 100,000 chances a second.

- **Machines**: 5 carry the peak at 20,000 a second each (assumed); run 10 at half load, so some can fail.
- **Trained again every few hours** on views whose 10 minutes are over.
- **Watched**: expected over real clicks by hour, ad and site.

> **More detail.**
>
> - Between two trainings, a stream job counts each new ad's views and clicks for its estimate (deep dive below).
> - The 25 ads of a page are scored in one call, as [a batch](wiki:model-serving#one-at-a-time-or-in-batches). If the model is late, a [fallback](wiki:model-serving#when-the-model-is-late) is each ad's own click rate of the past week.

## Deep dives

### A chance that is money

![Three ads for one place: the spice box wins at €0.45 a click and Bidnook earns €10.00 for 1,000 views; cookware's chance 20% too high gives €9.17, the spice box's €8.33, all three no change](visuals/adclick-auction.json)

An ad's 1,000 views are worth bid × chance × 1,000. The winner pays for each click the least bid that still wins.

- **Real chances**: the spice box, worth €11.00, beats cookware's €10.00 and pays €0.45 a click.
- **Cookware's chance 20% too high** (1.5 in 100): it wins at €0.73 a click, and 12.5 clicks for 1,000 views, not 22, bring €9.17.
- **Only the sizes against each other count here**: the winner 20% too high gives €8.33, all three nothing. The true size counts for floor prices and budget forecasts.

![Trained on 1 view without a click in 10, the model says q, 8.82 times the clicks of day 7; corrected back, p expects 1.006 times, and near in each band](visuals/adclick-calibration.json)

[Keeping 1 view without a click in 10](wiki:design-fraud-detection#one-fraud-in-a-thousand) makes the odds of a click 10 times too high. Correct them before the auction reads them.

$$
p = \frac{q}{q + 10(1 - q)}
$$

Here q is what the sample's model says, and p the chance for a real view: 0.0917 becomes 0.0100.

- **Checked on day 7**: 19,573 clicks expected, 19,452 there.

### Values in the millions

![8 million pages hashed into tables of 4 to 268 million rows: with 67 million, 11.2% share their row and the table weighs 4.29 GB](visuals/adclick-hashing.json)

Pages keep coming, 8 million in 30 days. Hash each to a row of a fixed table: a new page has a row at once.

- **With 67 million rows**, 11.2% of pages share their row with another.
- **An embedding for each row**: 16 numbers of 4 bytes, 4.29 GB, in memory.

> **More detail.**
>
> - A bigger table shares fewer rows and weighs more: with 268 million rows, 2.9% and 17.18 GB.
> - (1 − 1/rows) to the power of pages − 1 is the chance that no other page lands on a page's row; the share is 1 minus that.
> - Most pages that share a row are rare pages with few views, so the harm is small. A page with many views can have a row of its own in a list kept beside the table.

### An ad an hour old

![An hour and 1,000 views in, a new ad's own rate says 1.00 in 100 and the estimate, starting from 1.2, says 1.13; at 10,000 views 1.53 and 1.475, against a real 1.5](visuals/adclick-new.json)

A new ad has words, a campaign and an advertiser: a model of those gives a start p₀. Its own clicks then take over.

$$
\text{estimate} = \frac{c + n \, p_0}{v + n}
$$

Here c is the ad's clicks, v its views, and the start counts as n views (2,000): 3 clicks in 500 views give 27 ÷ 2,500 = 1.08 in 100.

- **At an hour**, 10 clicks in 1,000 views: own rate 1.00 in 100, estimate 1.13, real 1.5.

> **More detail.**
>
> - Over 1,000 runs, an hour in, the own rate is off by 0.31 in 100, the estimate by 0.21.
> - n is a setting: chosen on last month's new ads (assumed), never on the ad being scored.
> - Only ads that win are shown, so only they get clicks: a new ad whose start is too low may never win, and its estimate never moves, as in [what it chose to show](wiki:design-recommendations#what-it-chose-to-show). Give ads under 2,000 views a share of 1 view in 100, marked in the log; if those earn 8 in 10 of the usual (assumed), that costs 2 in 1,000.

### Clicks that depend on the position

![In the logs the top place gets 1.84 times the middle's clicks, as better ads win it; with the ad a feature too, the model finds 1.65, the made-up truth](visuals/adclick-position.json)

A page sells one place, and every ad of its auction is scored there. Top places sell for more and better ads win them, so the logs flatter the top, and its clicks go into those ads' weights.

- **The position as a feature**, in training and scoring, as for [a home page](wiki:design-recommendations#what-it-chose-to-show). This assumes it multiplies every ad's odds by one factor, and that the features hold why an ad won the top.
- **Or a model of being seen** times one of a click once seen, assuming being seen depends on the position and device, not the ad.
- **Both need the same ads in several places**: 20 to 60 in 100 of an ad's views are at the top.

### The whole design

![The whole design: sites ask the auction, the model scores 25 ads, a log keeps each view, and clicks and purchases joined to it train the next model, checked for calibration](visuals/adclick-design.json)

A chance right on average and in every slice, with hashed features, new ads started from their words, and labels that wait.

> **More detail.**
>
> - **What to say in order**: how the chance is used, why accuracy says nothing, log loss against a constant, the sample and its correction, calibration by slice, hashing, new ads, the position, late purchases, and the machines for 100,000 a second.
> - **Expect a follow-up on budgets**: an advertiser whose budget runs out leaves the auction. Pacing spreads a budget over the day, and is not the click model's.
> - **Expect a follow-up on fairness**: a feature such as the reader's topics can keep an ad for jobs or housing away from a group. Measure who sees which ads.
