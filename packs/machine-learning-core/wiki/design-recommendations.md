+++
title = "Design video recommendations"
topics = ["Case studies"]
order = 3
+++

![Dalia opens Clipmere: four sources find 800 of 20 million videos, a ranking model keeps 100, and a last step leaves the 20 her home page shows](visuals/recs-home.json)

**Clipmere** is a made-up video app: 40 million people open its home page each day, and it holds 20 million videos, 300,000 of them new each day. The page shows 20. Its numbers are assumptions.

## Problem framing

![What to ask about Clipmere's home page, and three things to leave out](visuals/recs-scope.json)

Ask what the page is for: here, time people are glad they spent.

- **The prediction**: for one person now, each video's chance of a click, minutes and regret.
- **The decision**: which 20 videos, in which order.
- **Out of scope**: search, the next video while one plays, and ads.

> **More detail.**
>
> - [A news feed](wiki:design-news-feed) shows the posts of the accounts someone follows, newest first, and its design is about storing them. Here the page chooses from the whole catalog, and the hard part is the model.

## Metrics

![Before it ships, recall@k on watches it never trained on; once used, an A/B test of minutes, survey answers and returns, each with what it can't say](visuals/recs-measures.json)

Offline numbers choose what to test, and an [A/B test](wiki:offline-and-online-evaluation) decides.

- **recall@k**: the share of the next day's watches found in the model's first k, as in [measuring a search](wiki:vector-search#measuring-a-search).
- **Minutes a day**: a long video counts as much as a good one.
- **"Worth your time?"**: a survey after a few views.
- **Back within 7 days**: slow, and hard to fool.

> **More detail.**
>
> - recall@k counts only videos the old page showed and someone watched. A good video that was never shown can't score, which is why the test decides.

## Data and features

![A row is one video shown: Dalia's last 50 videos, the video's length and age, the hour and place on the page, then her click and 9 minutes watched](visuals/recs-rows.json)

One row is one video shown: 40 million pages of 20 make 800 million rows a day.

- **The user**: the last 50 videos, recent searches, country, language, device.
- **The video**: its channel, topic, title words, length, and age in hours.
- **The moment**: the hour, and the place on the page.
- **The labels**: a click, the minutes, and a survey answer from the few asked.

> **More detail.**
>
> - Store the features with the row as they were when the page was shown (see [training-serving skew](wiki:training-serving-skew#joined-as-it-is-today)).
> - **Personal data** (assumed): watches are kept while the account lives. A person can pause the history or delete any of it; paused, the page uses only country, language, device and hour, as for a user who isn't signed in.

## Model

![The user tower turns what is known of Dalia into 64 numbers when she opens the page; the video tower did it ahead for 20 million videos; a vector index finds the 400 nearest](visuals/recs-towers.json)

A baseline first: the country's most watched videos, the same for all. Then two models: one finds a few hundred, one orders them.

- **Two towers** for candidates: each turns its side into 64 numbers, a score is their [dot product](wiki:tokens-and-embeddings#comparing-two-vectors), and a [vector index](wiki:vector-search) finds the 400 nearest.
- **The ranking model** predicts a click, the minutes and regret for each of the 800: a network with three outputs, or [boosted trees](wiki:gradient-boosting#boosted-trees-on-tables) for each.
- **Trained** on 30 days of rows with log loss (squared error for the minutes), and checked on the next day. The page orders by one score, below.

> **More detail.**
>
> - The towers never see a user and a video together, which keeps them cheap. The ranking model can mix the two, and has time for 800, not 20 million.
> - A tiny two-tower model is trained in this page's sources (deep dive below): on the next day, recall@5 is 0.39 for the most watched videos and 0.62 for the corrected towers.
> - YouTube's paper of 2016 on its recommendations describes the same two stages: candidates from millions of videos down to hundreds, then a ranking model.

## Serving and monitoring

![Clipmere's 200 ms: 40 of network, 40 for the four sources side by side, 30 for features, 60 for ranking, 10 for the last step and 20 to spare](visuals/recs-budget.json)

A source that is late is left out, and the others fill the page.

- **Video vectors are made every few hours**: a new video is found the same day.
- **[Trained again](wiki:retraining-and-rollout#when-to-train-again) each day**, on rows whose labels are in.
- **Watched**: empty pages, minutes and survey answers by country, and how many channels are shown.

> **More detail.**
>
> - 20 million vectors of 64 numbers at 4 bytes are 5.12 GB: an index fits in one machine's memory, and copies of it serve the load.
> - Between two trainings, the last step takes a video or a channel off in minutes, by a rule.

## Deep dives

### Candidates first, then ranking

![A batch of four watches: each user's chances over the batch's four videos, the right one on the diagonal; row 1 gives 0.82, a loss of 0.20](visuals/recs-batch.json)

Training needs wrong answers: the batch's other videos serve. For each watch, the softmax over the batch should put its own video first.

$$
\text{loss}_i = -\log \frac{e^{u_i \cdot v_i}}{\sum_{j=1}^{B} e^{u_i \cdot v_j}}
$$

Here uᵢ is the user tower's vector for the i-th watch of a batch, vⱼ the video tower's for its j-th video, and B the watches in a batch (16 in a tiny model trained for these pictures, 1,000 at Clipmere).

![In a batch of 1,000, a video in 5 watches in 100 is there 50 times, so subtract log 50 = 3.9; the tiny model, corrected, gets a recall@5 of 0.62 against 0.42](visuals/recs-popular.json)

A hit is a wrong answer in nearly every batch, so it is pushed down too often. In training, take from each score the log of its expected count in a batch.

- **A hit in 5 watches in 100** is there about 50 times, so its term below the line counts 50 times: subtract log 50 = 3.9.
- **The tiny model**: a cooking fan's chance of the cooking hit is 0.09 without it and 0.26 with it; the truth is 0.27.

> **More detail.**
>
> - A video in 1 watch in 10,000 is there 0.1 times: log 0.1 adds 2.3 to its score.
> - The tiny model has 40 videos in 4 topics; its user tower takes only the topic a user watched most, and its video tower only the id. Over 30 seeds, recall@5 is 0.42 in the middle without the correction (0.28 to 0.54) and 0.62 with it (0.60 to 0.64).

### Clicks, minutes or regret

![Three videos for Dalia: the chance of a click puts 10 hacks first, the minutes the cup final, and a score with regret taken away sourdough](visuals/recs-objectives.json)

Clicks reward the title, minutes the long video, and only people can say what they regret.

$$
\text{score} = ŷ_{\text{click}} + 0.03 \, ŷ_{\text{min}} - 2 \, ŷ_{\text{regret}}
$$

Here ŷ is what the ranking model predicts for one showing: the chance of a click, the minutes, and the chance of a "no" to "worth your time?".

- **The weights are a product decision**, not learned: an A/B test tries 0.03 against 0.06 a minute, and weighs the minutes against the survey answers.

> **More detail.**
>
> - Regret is learned from the few who answer the survey, and predicted for every showing.

### New users and new videos

![At minute zero a new user brings a country, device, hour and where they came from, a new video its channel, title, picture and length; one place in 20 gives each new video about 133 showings](visuals/recs-new.json)

The towers take more than ids, so what comes with a new user or video gives a vector.

- **A new user**: country, language, device, hour, the link they came from, until a few videos make a history.
- **A new video**: its channel's past, its title and picture as vectors, its length.
- **One place in 20 for videos under a day old**: about 133 showings for each. If they get 6 in 10 of the usual minutes (assumed), the page loses 2 in 100.

### What it chose to show

![Twenty new cooking videos for 30 days: shown by their clicks so far, the 3 shown most hold 1 of the real best 3; with 1 page in 10 at random, 2](visuals/recs-loop.json)

A video never shown has no clicks in the logs, so the next model doesn't show it either ([a model that learns from what it showed](wiki:retraining-and-rollout#a-model-that-learns-from-what-it-showed)).

- **The popular gets more popular**: ranked by clicks so far, those lucky early keep the row. 223 clicks per 1,000 pages; the best 3 would get 263.
- **1 page in 10 at random**, each video with the same known chance: a fair sample of click rates, and 237.
- **The place**: the 1st is clicked more for being 1st. Give the model the place in training, and the 1st for every video when scoring.

> **More detail.**
>
> - Over 100 seeds the 3 shown most hold 0.83 of the best 3 on average by clicks and 1.96 with random pages; clicks per 1,000 pages 227 and 254, and 282 with the best 3.
> - Weighting a random page's views by 1 ÷ their chance is fair only if every video had the same, known chance. Some are never shown at random, such as a video for adults to a child.

### The whole design

![The whole design: the home page asks four sources and a ranking model, and the log of what was shown, with survey answers, trains the models each day](visuals/recs-design.json)

Several sources, outcomes joined by tested weights, and a log of what was shown, where, and whether at random.

> **More detail.**
>
> - **What to say in order**: what the page is for, the funnel and its times, two towers and their loss, the correction for hits, outcomes joined by tested weights, new users and videos, the loop and random pages, and an A/B test that decides.
> - **Expect a follow-up on creators**: a change of the ranking changes what people upload. Watch the first views of new channels too.
> - **Expect a follow-up on variety**: the last step's 2 per channel is a rule. Measure what it costs in minutes with a test.
