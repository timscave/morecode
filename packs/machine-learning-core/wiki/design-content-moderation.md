+++
title = "Design content moderation"
topics = ["Case studies"]
order = 6
+++

![Post 7746 on Pebblepost: no list or rule matches, the scam model says 0.62, so the post is kept out of feeds and waits second for a person, by expected harm, and a reviewer removes it after 140 views](visuals/moderate-post.json)

**Pebblepost** is a made-up social network: 20 million posts of text and photos and 2 billion views a day. It must find posts breaking its policy before many see them. Its numbers are assumptions.

## Problem framing

![What to ask about Pebblepost's moderation, and three things to leave out](visuals/moderate-scope.json)

Ask which harms the policy names. Here five: **spam**, a **scam**, **harassment**, a **threat** and **violence**.

- **The prediction**: for each post and harm, the chance it breaks that rule.
- **The decision**: remove, ask a person, or leave up.
- **Not the model's**: known child-abuse images are matched by hash against the lists of the bodies the law lets hold them, and reported as the law of the country says.

> **More detail.**
>
> - Ask whether a post may stay up while it waits for a person, and whether "less seen" is an answer too. Here a post that waits is kept out of feeds.

## Metrics

![Two misses of a day: 400 spam posts seen 10 times each are 4,000 views, one threat seen 30,000 times is 30,000](visuals/moderate-views.json)

Count **views of harmful posts per 10,000 views**: one post can be seen once or a million times.

- **Pebblepost's level**: 10 in 10,000 (assumed), from a weekly sample of views.
- **Before it ships**: precision and recall per harm, on labelled posts.
- **Wrong removals**: removals overturned on appeal, and the wrong share of a labelled sample of removals.

> **More detail.**
>
> - Meta reports **prevalence**: estimated views of violating content divided by all content views, from samples of views labelled by reviewers. YouTube's **violative view rate** (spam left out) is the share of views on violating videos, from a sample sent to reviewers (2021).

## Data and features

![Labels from reviewers, user reports, appeals and a random sample of views: how many a day, and what each sees](visuals/moderate-labels.json)

Most labels are of flagged posts and say little about the rest.

- **Reviewers' decisions**: many, but only on flagged posts.
- **User reports**: fast, often wrong, only on what users saw.
- **A random sample of views**: few, and unbiased for what is missed. 100,000 views a week hold about 5 threats at 1 in 20,000: too few. Draw more where the model's chance is high, and weight each view by 1 ÷ its chance of being drawn, never 0.

> **More detail.**
>
> - Each label records the policy's version: a post labelled under last month's rule may be wrong under today's.
> - At 1 in 20,000, the 5 threats give 0.21 to 1.17 in 10,000, and 7 weeks in 1,000 find none.

## Model

![What the model reads, the text, the photo and the account, and one head for each harm; for post 7746, scam 0.62 and spam 0.20](visuals/moderate-model.json)

First, rules and lists. Then one network with a head for each harm: a post can be spam and a scam.

- **Text and photo**: a pretrained language model [fine-tuned](wiki:fine-tuning) on Pebblepost's labels, and a [convolutional network](wiki:convolutional-networks) pretrained on other photos.
- **The account**: its age, past removals, accounts sharing its device.
- **Trained** on last month's labels, a log loss for each head, checked on the next week's.
- **Calibrated**, as in [calibration](wiki:classification-metrics#calibration), for the thresholds [below](#who-decides-the-model-a-person-or-both).

## Serving and monitoring

![To measure about 1 harmful view in 1,000: 10,000 random views give 0.54 to 1.84 in 1,000, 100,000 give 0.82 to 1.22, and take 417 hours to label](visuals/moderate-sample.json)

Each post is scored before anyone sees it, and again when its views grow fast.

- **The sample**: at 1 in 1,000, 100,000 views a week give about a fifth either way.
- **[Watched](wiki:monitoring-and-drift)**: removals and queues by harm each hour, the oldest post waiting, overturned removals.
- **[Trained again](wiki:retraining-and-rollout#when-to-train-again) each week** on new labels.

## Deep dives

### Policies change faster than a model

![A rule ships in minutes, a model that reads the policy in hours, a trained model in days or weeks; and how each is checked](visuals/moderate-policy.json)

A new scam can't wait weeks for labels: ship the fastest way good enough, then replace it.

- **A rule or a list**, in minutes: a link, a phrase, a known photo.
- **A language model reading the policy** [in its prompt](wiki:prompts-and-context), in hours: €0.001 a post (assumed), €20,000 a day on all, so only what a cheap model sends.
- **A trained model**, in days or weeks, once there are labels: €0.00002 a post (assumed).

> **More detail.**
>
> - Check the language model on 500 posts the policy team labelled, enough threats among them, as in [evaluating LLM systems](wiki:llm-evaluation). A post can carry [instructions to it](wiki:prompt-injection-and-guardrails).
> - "Llama Guard" describes a model given its categories in its prompt (2023).

### Who decides: the model, a person, or both

![Harassment alone, on a day: 7,445 posts removed by the model alone, 17,396 to people, 1,900 harassment posts missed; 29 people at 5 hours each, 87 on a day with three times the posts](visuals/moderate-bands.json)

The model removes alone above one threshold, a person decides between two, nothing happens below. For harassment:

- **Alone from a chance of 0.90**: what it removes alone is harassment 95 times in 100 (90 times at 0.90 itself, more above).
- **To a person from 0.2**: 17,396 posts a day, 29 people at an assumed 30 s a post and 5 hours a day each.
- **Three times the posts** need 87 for harassment alone; other harms add to it, and the queue's order decides what waits.

![Four waiting posts ordered by views to come × chance × the cost of a miss: harassment 15,000, post 7746 12,400, a threat 6,000, spam 1,440](visuals/moderate-queue.json)

Order the queue by expected harm: the views a post would get if left up × its chance × the cost of a miss [below](#one-threshold-for-each-harm). Waiting, it is seen only from search and profiles.

> **More detail.**
>
> - The scores are made up, with shares worked out exactly. The 1,900 missed are about 1 harassment post in 10.
> - Reviewers see what nobody should see all day. A 2019 study on live review queues found grayscale lowered its emotional impact and a full blur hard to work with. A 2020 study with paid online workers found blurring they could lift lowered it without losing accuracy or speed.

### One threshold for each harm

![The same model gives a precision of 90.1% for spam, 47.4% for harassment and 4.3% for threats; and a person looks from 0.5 for spam, 0.2 for harassment and 0.01 for a threat](visuals/moderate-threshold.json)

Harms differ in rarity and in what a miss costs. Take a model that finds 9 harmful posts in 10 and flags 1 harmless post in 1,000:

- **Spam**, 1 post in 100: right 90 times in 100.
- **Threats**, 1 post in 20,000: right 4.3 times in 100.
- **From the costs**: a person looks when chance × a miss's cost, in reviews, is over 1, as in [choosing the threshold from the costs](wiki:classification-metrics#choosing-the-threshold-from-the-costs).

### Dialects, irony and getting around it

![Assumed: 1.16 harmless posts in 1,000 flagged on average, 0.8 in standard English, 4.0 in a regional dialect](visuals/moderate-groups.json)

An average can hide a group: measure flagged harmless posts for each group of speakers.

- **A 2019 paper**: a classifier flagged 46% of tweets in African American English that the labellers had not called offensive, against 9% in white-aligned English.
- **Irony and quotes**: a joke among friends, or a quoted threat being reported, needs context.
- **Getting around it**: changed spellings, text in photos, edited copies, new accounts; photo hashes, account signals and weekly labels help.

> **More detail.**
>
> - The paper is "The Risk of Racial Bias in Hate Speech Detection"; a model inferred each tweet's dialect from its words. Its classifier was more accurate on that group's tweets, 94% against 88%: accuracy hid the gap.
> - Appeals: the author sees which rule, which post, and whether a person decided. Here 1 appealed removal in 5 is overturned (assumed): a lower bound on wrong removals. Missed posts never get an appeal.

### The whole design

![The whole design: lists and rules, a model with a head for each harm, a queue ordered by expected harm, reviewers, and labels from reviews and a random sample of views](visuals/moderate-design.json)

Rules for minutes, a model with thresholds per harm, people for the middle, and a weighted random sample of views.

> **More detail.**
>
> - **What to say in order**: the harms and who decides, views and not posts, labels and their bias, rules then a model, thresholds and costs for each harm, the queue and its people, groups of speakers, getting around it, and the weighted sample.
> - **Expect a follow-up on a new language**: until it has labels, send more of its posts to people who read it, and measure its own rates.
> - **Expect a follow-up on a spike**: raise the lower threshold of the least costly harms for the day, and keep the worst first.
