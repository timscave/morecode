+++
title = "Design video recommendations"
topics = ["Case studies"]
order = 3
+++

![Dalia opens Clipmere: four sources find 800 of 20 million videos, a ranking model keeps 100, and a last step leaves the 20 her home page shows](visuals/recs-home.json)

**Clipmere** is a made-up video app: 40 million people open its home page each day. It holds 20 million videos, 300,000 new each day. The page shows 20. Its numbers are assumptions.

## Problem framing

![What to ask about Clipmere's home page, and three things to leave out](visuals/recs-scope.json)

Ask what the page is for: here, time people are glad they spent.

- **The prediction**: for one person now, each video's chance of a click, minutes and regret.
- **The decision**: which 20 videos, in which order.
- **Out of scope**: search, the next video while one plays, and ads.

> **More detail.**
>
> - [A news feed](wiki:design-news-feed) shows the posts of followed accounts, newest first, and its design is about storing them. Here the page chooses from the whole catalog, and the hard part is the model.
> - The trending source is a count of recent views, as in [top videos](wiki:design-top-videos).

## Metrics

![Before it ships, recall@k on watches it never trained on; once used, an A/B test of minutes, survey answers and returns, each with what it can't say](visuals/recs-measures.json)

Offline numbers choose what to test, and an [A/B test](wiki:offline-and-online-evaluation) decides.

- **recall@k**: the share of the next day's watches in the candidates' first k, as in [measuring a search](wiki:vector-search#measuring-a-search). **Log loss** for the ranking.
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
- **The video**: its channel, topic, title words, length, age in hours.
- **The moment**: the hour, and the place on the page.
- **The labels**: a click, the minutes, and a survey answer from the few asked.

> **More detail.**
>
> - Store the features with the row as they were when the page was shown (see [training-serving skew](wiki:training-serving-skew#joined-as-it-is-today)).
> - **Personal data** (assumed): watches are kept while the account lives. A person can pause the history or delete any of it; paused, the page uses only country, language, device and hour, as for a user who isn't signed in.

## Model

![The user tower turns what is known of Dalia into 64 numbers when she opens the page; the video tower did it ahead for 20 million videos; a vector index finds the 400 nearest](visuals/recs-towers.json)

A baseline first: the country's most watched videos for all. Then one model finds a few hundred, one orders them.

- **Two towers**: each turns its side into 64 numbers, the score is their [dot product](wiki:tokens-and-embeddings#comparing-two-vectors), and a [vector index](wiki:vector-search) finds the 400 nearest.
- **The ranking model** predicts a click, the minutes and regret for each of the 800: a network with three outputs, or [boosted trees](wiki:gradient-boosting#boosted-trees-on-tables) for each.
- **Trained** on 30 days of rows with log loss (squared error for minutes), checked on the next day.

> **More detail.**
>
> - The towers never see a user and a video together, which keeps them cheap. The ranking model can mix the two, and has time for 800, not 20 million.
> - A tiny two-tower model is trained in this page's sources (deep dive below): on the next day, recall@5 is 0.39 for the most watched videos and 0.62 for the corrected towers.
> - YouTube's paper of 2016 on its recommendations describes the same two stages: candidates from millions of videos down to hundreds, then a ranking model.

## Serving and monitoring

![Clipmere's 200 ms: 40 of network, 40 for the four sources side by side, 30 for features, 60 for ranking, 10 for the last step and 20 to spare](visuals/recs-budget.json)

A late source is left out; the others fill the page.

- **The last 50 videos** change within seconds of a watch: the user tower runs when the page opens.
- **[Trained again](wiki:retraining-and-rollout#when-to-train-again) each day**, on rows whose labels are in.
- **Watched**: empty pages, minutes and survey answers by country, and how many channels are shown.

> **More detail.**
>
> - Video vectors are made every few hours, so a new video is found the same day.
> - 20 million vectors of 64 numbers at 4 bytes are 5.12 GB: an index fits in one machine's memory, and copies of it serve the load.
> - Between two trainings, the last step takes a video or a channel off in minutes, by a rule.

## Deep dives

### Candidates first, then ranking

![A batch of four watches, of each topic's hit: each user's chances over the batch's four videos, the right one on the diagonal; row 1 gives 0.82, a loss of 0.20](visuals/recs-batch.json)

Training needs wrong answers: the batch's other videos. For each watch, the softmax over the batch should put its own video first.

$$
\text{loss}_i = -\log \frac{e^{u_i \cdot v_i}}{\sum_{j=1}^{B} e^{u_i \cdot v_j}}
$$

Here uᵢ is the user tower's vector for the i-th watch, vⱼ the video tower's for the j-th video, and B the watches in a batch: 16 in the tiny model of these pictures, 1,000 at Clipmere.

![In a batch of 1,000, a video in 5 watches in 100 is there 50 times, so subtract log 50 = 3.9; the tiny model, with batches of 16 and corrected, gets a recall@5 of 0.62 against 0.42](visuals/recs-popular.json)

A hit is a wrong answer in nearly every batch, so it is pushed down too often. In training only, subtract from each score the log of its expected count in a batch; serving uses the plain dot product.

- **A hit in 5 watches in 100** is there about 50 times: subtract log 50 = 3.9.

> **More detail.**
>
> - In the tiny model, a cooking fan's chance of the cooking hit goes from 0.09 to 0.26 with it; the truth is 0.27.
> - A video in 1 watch in 10,000 is there 0.1 times: log 0.1 adds 2.3 to its score.
> - The tiny model has 40 videos in 4 topics. Its user tower sees only a user's favourite topic, its video tower only the video's id.
> - Over 30 seeds, recall@5 stays at 0.60 to 0.64 corrected, and swings from 0.28 to 0.54 without.

### Clicks, minutes or regret

![Three videos for Dalia: the chance of a click puts 10 hacks first, the minutes the cup final, and a score with regret taken away sourdough](visuals/recs-objectives.json)

Clicks reward the title, minutes the long video, and only people can say what they regret.

$$
\text{score} = ŷ_{\text{click}} + 0.03 \, ŷ_{\text{min}} - 2 \, ŷ_{\text{regret}}
$$

Here ŷ is what the ranking model predicts for one showing: a click, the minutes, and a "no" to "worth your time?".

- **The weights are a product decision**, not learned: A/B tests try 0.03 against 0.06 a minute, say.

> **More detail.**
>
> - Regret is learned from the few who answer the survey, and predicted for every showing.

### New users and new videos

![At minute zero a new user brings a country, device, hour and where they came from, a new video its channel, title, picture and length; one place in 20 gives each new video about 133 showings](visuals/recs-new.json)

The towers take more than ids, so a new user or video has a vector at once.

- **A new user**: country, language, device, hour, the link they came from.
- **A new video**: its channel's past, its title and picture as vectors, its length.
- **One place in 20** goes to videos under a day old. At 6 in 10 of the usual minutes (assumed), the page loses 2 in 100.

### What it chose to show

![Twenty new cooking videos for 30 days, the real best 3 furthest right: shown by their clicks so far, the 3 shown most hold 1 of them; with 1 page in 10 at random, 2](visuals/recs-loop.json)

A video never shown has no clicks, so the next model doesn't show it either ([a model that learns from what it showed](wiki:retraining-and-rollout#a-model-that-learns-from-what-it-showed)).

- **The popular gets more popular**: ranked by clicks so far, those lucky early keep the row: 223 clicks per 1,000 pages, against 263 for the best 3.
- **1 page in 10 at random**, from one pool such as the day's new videos, each with the same known chance: fair click rates, and 237 clicks. Over all 20 million, 0.2 showings a day each.
- **The place**: the 1st is clicked more for being 1st. Train with the place, and score every video as 1st; this assumes the place changes all odds by one factor.

> **More detail.**
>
> - Over 100 seeds, the 3 shown most hold 0.83 of the real best 3 by clicks and 1.96 with random pages.
> - Weighting a random page's views by 1 ÷ their chance is fair if every video's chance was known and above 0, equal or not. A video that could never be picked, such as one for adults on a child's page, can't be weighted.

### The whole design

![The whole design: the home page asks four sources and a ranking model, and the log of what was shown, with survey answers, trains the models each day](visuals/recs-design.json)

Several sources, outcomes joined by tested weights, and a log of what was shown, where, and whether at random.

> **More detail.**
>
> - **What to say in order**: what the page is for, the funnel and its times, two towers and their loss, the correction for hits, outcomes joined by tested weights, new users and videos, the loop and random pages, and an A/B test that decides.
> - **Expect a follow-up on creators**: a change of the ranking changes what people upload. Watch the first views of new channels too.
> - **Expect a follow-up on variety**: the last step's 2 per channel is a rule. Measure what it costs in minutes with a test.
