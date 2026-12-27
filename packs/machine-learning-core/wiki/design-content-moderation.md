+++
title = "Design content moderation"
topics = ["Case studies"]
order = 6
+++

![Post 7746 on Pebblepost: no list or rule matches, the scam model says 0.62, so the post waits for a person by expected harm, and a reviewer removes it after 140 views](visuals/moderate-post.json)

**Pebblepost** is a made-up social network: 20 million posts a day, in text and photos, and 2 billion views. It has to find posts that break its policy before many people see them. Its numbers are assumptions.

## Problem framing

![What to ask about Pebblepost's moderation, and three things to leave out](visuals/moderate-scope.json)

Ask which harms the policy names and who decides. Here there are five: **spam**, a **scam**, **harassment**, a **threat** and **violence**.

- **The prediction**: for each post and harm, the chance that the post breaks that part of the policy.
- **The decision**: remove, send to a person, or leave it up.
- **Not the model's**: known pictures of the abuse of children are matched against lists held by the bodies that may hold them, and the law of the country says what is reported.

> **More detail.**
>
> - Ask whether a post may stay up while it waits for a person, and whether "less seen" is an answer too. Here a post that waits is kept out of recommendations.

## Metrics

![Two misses of a day: 400 spam posts seen 10 times each are 4,000 views, one threat seen 30,000 times is 30,000](visuals/moderate-views.json)

Count **views of harmful posts per 10,000 views**, not harmful posts: one post can be seen once or a million times.

- **Pebblepost's level**: 10 in 10,000 (assumed), measured on a random sample of views each week.
- **Before it ships**: precision and recall for each harm, on a labelled sample of all posts.
- **Wrong removals**: the share of removals overturned, for each harm.

> **More detail.**
>
> - Meta reports **prevalence**: estimated views of violating content divided by all content views, from samples of views labelled by reviewers (its page, updated 6 March 2025). YouTube's **violative view rate** is the share of views on violating videos, from a sample sent to reviewers (2021).

## Data and features

![Labels from reviewers, user reports, appeals and a random sample of views: how many a day, and what each sees](visuals/moderate-labels.json)

Most labels come from posts someone already flagged, so they say little about what nobody flagged.

- **Reviewers' decisions**: many, but only on what the model or a user flagged.
- **User reports**: fast and often wrong, and only on what users saw.
- **A random sample of views**: few, but the only fair view of what is missed.

> **More detail.**
>
> - Each label records the policy's version: a post labelled under last month's rule may be wrong under today's.
> - What the model flags is what gets labelled, so its blind spots stay blind: the random sample is what breaks that loop.

## Model

![What the model reads, the text, the photo and the account, and one head for each harm; for post 7746, scam 0.62 and spam 0.20](visuals/moderate-model.json)

First, rules and lists. Then one network for text and photos with a head for each harm, as a post can be both spam and a scam.

- **The text**: a pretrained language model, [fine-tuned](wiki:fine-tuning) on Pebblepost's labels.
- **The photo**: a [convolutional network](wiki:convolutional-networks), pretrained on other photos.
- **The account**: its age, its past removals, how many accounts share its device.
- **Trained** on last month's labels with a log loss for each head, checked on the next week's.
- **Calibrated**: each head's chance is checked against labels, as in [calibration](wiki:classification-metrics#calibration), and goes to the thresholds [below](#who-decides-the-model-a-person-or-both).

## Serving and monitoring

![To measure about 1 harmful view in 1,000: 10,000 random views give 0.54 to 1.84 in 1,000, 100,000 give 0.82 to 1.22, and take 417 hours to label](visuals/moderate-sample.json)

A post is scored when it is posted, before anyone sees it, and again when its views grow fast.

- **The metric needs a random sample of views**: at 1 in 1,000, 100,000 views a week give an interval of about a fifth either way.
- **[Watched](wiki:monitoring-and-drift)**: removals and queue sizes by harm each hour, the age of the oldest post waiting, overturned removals.
- **[Trained again](wiki:retraining-and-rollout#when-to-train-again) each week**, on the week's new labels.

## Deep dives

### Policies change faster than a model

![A rule ships in minutes, a model that reads the policy in hours, a trained model in days or weeks; and how each is checked](visuals/moderate-policy.json)

A new scam or rule can't wait weeks for labels: use the fastest way that is good enough, then replace it.

- **A rule or a list**, in minutes: a link, a phrase, a known photo. Checked on last week's posts it would have hit.
- **A language model that reads the policy** [in its prompt](wiki:prompts-and-context), in hours: €0.001 a post (assumed) is €20,000 a day on every post, so it reads only those a cheap model sends.
- **A trained model**, in days or weeks, once there are labels: €0.00002 a post (assumed).

> **More detail.**
>
> - Check the language model against 500 posts the policy team labelled before it acts on any, as in [evaluating LLM systems](wiki:llm-evaluation). A post is text it reads, so a post can carry [instructions to it](wiki:prompt-injection-and-guardrails). The paper "Llama Guard: LLM-based Input-Output Safeguard for Human-AI Conversations" describes a model given its categories in its prompt (2023).

### Who decides: the model, a person, or both

![Harassment on a day: 7,445 posts removed by the model alone, 17,396 to people, 1,900 harassment posts missed; 29 people at 5 hours each, 87 on a day with three times the posts](visuals/moderate-bands.json)

The model removes alone above one threshold, a person decides between two, and nothing happens below.

- **Alone from a chance of 0.90**, where its removals are right 95 times in 100: the precision asked for.
- **To a person from 0.2**: 17,396 posts a day, 145 hours at 30 s each (assumed), 29 people at 5 hours of review each.
- **A day with three times the posts** needs 87: the queue grows, and its order decides what waits.

![Four waiting posts ordered by views to come × chance × severity: harassment 9,000, post 7746 7,440, a threat 3,000, spam 720](visuals/moderate-queue.json)

Order the queue by expected harm: the posts about to be seen most go first.

> **More detail.**
>
> - The scores are made up, with shares worked out exactly. The 1,900 missed are about 1 harassment post in 10.
> - Reviewers see what nobody should see all day. A 2019 study on live review queues found grayscale lowered its emotional impact and a full blur hard to work with. A 2020 study with paid online workers found blurring they could lift lowered it without losing accuracy or speed.

### One threshold for each harm

![The same model gives a precision of 90.1% for spam, 47.4% for harassment and 4.3% for threats; and a person looks from 0.5 for spam, 0.2 for harassment and 0.01 for a threat](visuals/moderate-threshold.json)

Harms differ in how rare they are and what a miss costs, so each has its thresholds.

- **Rare harms get low precision**: a model that finds 9 in 10 and flags 1 harmless post in 1,000 is right 4.3 times in 100 on threats, 1 post in 20,000.
- **From the costs**: a person looks when the chance times a miss's cost is more than a review, as in [choosing the threshold from the costs](wiki:classification-metrics#choosing-the-threshold-from-the-costs).

### Dialects, irony and getting around it

![Assumed: 1.16 harmless posts in 1,000 flagged on average, 0.8 in standard English, 4.0 in a regional dialect](visuals/moderate-groups.json)

An average error can hide a group. Measure flagged harmless posts for each group of speakers.

- **What a paper found**: a classifier trained on one public set of labelled tweets flagged 46% of harmless tweets in African American English as offensive, against 9% in white-aligned English (2019).
- **Irony and quotes**: a joke among friends, or a post quoting a threat to report it, need the context.
- **Getting around it**: changed spellings, text inside photos, edited copies, new accounts. Near copies by a hash of the photo, account signals and new labels each week help.

> **More detail.**
>
> - The paper is "The Risk of Racial Bias in Hate Speech Detection". Its classifier was more accurate on that group's tweets, 94% against 88%: accuracy hid the gap.
> - Appeals: the author sees which rule, which post, and whether a person decided. Here 1 appealed removal in 5 is overturned (assumed). That measures wrong removals only: missed posts never get an appeal.

### The whole design

![The whole design: lists and rules, a model with a head for each harm, a queue ordered by expected harm, reviewers, and labels from reviews and a random sample of views](visuals/moderate-design.json)

Rules for minutes, a model for each harm with its thresholds, people for the middle, and views measured on a random sample.

> **More detail.**
>
> - **What to say in order**: the harms and who decides, views and not posts, labels and their bias, rules then a model, thresholds for each harm, the queue and its people, groups of speakers, getting around it, and the random sample.
> - **Expect a follow-up on a new language**: until it has labels, send more of its posts to people who read it, and measure its own rates.
> - **Expect a follow-up on a spike**: raise the lower threshold of the least severe harms for the day, and keep the worst first.
