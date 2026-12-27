+++
title = "Design visual search"
topics = ["Case studies"]
order = 5
+++

![Priya's photo of a chair: the chair is found and cropped, made a vector of 256 numbers, searched among the images in stock, the 200 nearest ranked again and grouped into 20 products, and the Arlo oak chair comes first](visuals/visual-search.json)

**Settlewood** is a made-up furniture shop: 5 million products from 20,000 sellers, 50 million studio photos. Shoppers send 300,000 photos a day; it has 200 ms to show the closest products. Its numbers are assumptions.

## Problem framing

![Three meanings of similar: the same product, the same style, or what people buy after looking, with where their pairs come from and what each costs](visuals/visual-similar.json)

Ask first what "similar" means: each meaning needs its own pairs.

- **The same product** first: the chair in the photo, if sold.
- **The same style** if not: other oak chairs.
- **Bought after looking**: left to [the recommendations](wiki:design-recommendations).

> **More detail.**
>
> - **Out of scope**: text search and whole-room photos, unless asked.
> - Good questions: is it one object or a room? Is a near copy from another seller the same product? Must out-of-stock products show?

## Metrics

![Five labelled shoppers' photos: one finds its product first and three in the first ten, so recall@1 is 0.2 and recall@10 is 0.6](visuals/visual-recall.json)

Offline, recall on shoppers' photos; online, an A/B test on what people buy.

- **Recall@k**: the share of photos whose one product is in the first k results, as in [measuring a search](wiki:vector-search#measuring-a-search). The first screen shows 10: watch recall@10.
- **Test photos**: 2,000 review photos kept aside.
- **The A/B test**: basket adds per photo search, orders within a week, searches with no click.

> **More detail.**
>
> - Keep the test photos' products, and their sellers, out of training, as in [the same seller on both sides](wiki:data-splits-and-leakage#the-same-seller-on-both-sides): new products arrive every day.
> - Count by category too: chairs can be good while lamps fail.

## Data and features

![Pairs of two studio photos of one product are many and clean, a review photo with the product bought is real but rarer, and a click after a search follows what was shown](visuals/visual-pairs.json)

A pair is two photos of one product: the model puts them close, and other products far.

- **Two studio photos of one product**: 5 million products with 10 photos each, free and clean, but with no room.
- **A review photo with the product bought**: 1.2 million (assumed), taken in real rooms.
- **A click after a search**: 60,000 a day, but only on what was shown, a [feedback loop](wiki:retraining-and-rollout#a-model-that-learns-from-what-it-showed).

## Model

![A batch of 4 pairs: cosines, then a softmax of each row; at τ = 1 the right one gets 0.35 and the mean loss is 1.01, at τ = 0.1 it is 0.15, most of it the two oak chairs, and 0.02 once training pushes them apart](visuals/visual-loss.json)

First, use a [pretrained network](wiki:transfer-learning)'s features with exact search on a sample of the products.

Then train that network on Settlewood's pairs with a **contrastive loss**: each photo of a batch should pick its partner, as in [two towers](wiki:design-recommendations#candidates-first-then-ranking).

$$
L = -\log \frac{e^{s_{+} / τ}}{\sum_{j} e^{s_{j} / τ}}
$$

L is one shopper's photo's loss; the batch's is the mean of its four. sⱼ is its cosine with studio photo j, s₊ with its own product's, and τ the **temperature** (the T of [generating text](wiki:generating-text#temperature)).

- **A small τ** sharpens the softmax: at 0.1 the loss comes from what looks alike.
- **The vector** is 256 numbers of length 1, compared by [cosine](wiki:tokens-and-embeddings#comparing-two-vectors).

> **More detail.**
>
> - The cosines are made up; the loss and chances are computed from them. The batch's other photos are its negatives, so larger batches give more.
> - The SimCLR paper found 0.1 the best of the temperatures it tried, from 0.05 to 1 (2020). CLIP learns its temperature, from 0.07 (2021).

## Serving and monitoring

![Settlewood's 200 ms: 40 of network, 30 to find and crop, 40 for the embedding, 40 for the index of what is in stock, 30 to rank again and make the page, and 20 to spare](visuals/visual-budget.json)

The parts add up. The embedding runs on a GPU one photo at a time: at 3.5 searches a second there is nothing to [batch](wiki:model-serving#one-at-a-time-or-in-batches).

- **New products**: embedded and indexed within an hour of arriving.
- **[Watched](wiki:monitoring-and-drift)**: clicks per search, the share told "nothing close", the time, by category.
- **[Trained again](wiki:retraining-and-rollout#when-to-train-again)** every few months: each new model means a new index.

## Deep dives

### Pairs, temperature and false negatives

![The shopper's photo of the Arlo chair at τ = 0.1: random negatives give a loss of 0.002, other oak chairs 0.51, and the same chair from a second seller 0.91](visuals/visual-negatives.json)

Random negatives add almost nothing to the loss once a model is trained, at τ = 0.1. **Hard negatives**, other oak chairs, teach what sets the Arlo apart.

- **Hard negatives**: one category per batch, or the last model's nearest.
- **False negatives**: S-88310, the Arlo chair from a second seller, counts as another product, and the loss pushes the two apart.
- **The fix**: merge duplicates by the maker's code or a near-identical photo first.

### A kitchen photo against a studio photo

![Made-up vectors, 200 photos: recall@10 1.00 with studio photos, the wrong test, 0.38 with kitchen photos, 0.78 cropped and 0.86 cropped with changed training photos](visuals/visual-kitchen.json)

The shop has studio photos; shoppers send a kitchen with a chair in it.

- **On studio photos**, recall@10 is 1.00, which says nothing about shoppers.
- **Find the object first**: a [detector](wiki:convolutional-networks#classify-detect-segment) draws a box, and the crop is searched.
- **Change the training photos**: crops, other light, rooms pasted behind, as in [augmentation](wiki:transfer-learning#augmentation).

> **More detail.**
>
> - A photo's made-up vector is its product's plus its background's; what a crop and changed photos remove is assumed. Over 100 seeds, kitchen photos give 0.3 to 0.5.
> - "Visual Discovery at Pinterest" detects the object first, then searches with its features (2017).

### Fifty million images in 200 ms

![50 million vectors of 256 numbers: 51.2 GB as 4-byte numbers, 25.6 GB as 2-byte ones, and 3.6 GB as 64-byte codes with an 8-byte id](visuals/visual-bytes.json)

Exact search reads all 51.2 GB per photo: about 0.2 s on one CPU server at an assumed 250 GB/s, over 40 ms. [IVF with probes](wiki:vector-search#searching-a-few-lists) reads a few lists of codes, of 3.6 GB in all.

- **In stock** filters during the search, as in [filters](wiki:vector-search#filters-updates-and-deletes): after it, few of the 200 might be left.
- **Ranked again**: the 200 by their full vectors, 25.6 GB of 2-byte numbers beside the codes, then grouped into 20 products.
- **Recall against exact search**: the share of the exact 200 nearest the index returns, set by the probes and the code size, as in [recall against speed](wiki:vector-search#recall-against-speed).

> **More detail.**
>
> - On a GPU, 25.6 GB read at about 2 TB/s take about 13 ms: exact search may be right there.

### A new model makes every vector useless

![Assumed: 3.5 hours to embed 50 million images again on 4 GPUs, 1 hour to build the index, 9,400 new images embedded twice, two indexes of 3.6 GB side by side, then 5% of searches, then all](visuals/visual-reindex.json)

A new model's vectors can't be compared with the old: every image is embedded again, into a second index.

- **Embed again**: about 3.5 hours on 4 GPUs (assumed), in batches.
- **New products meanwhile**: about 9,400 images, embedded by both models.
- **Switch in steps**: an [A/B test](wiki:offline-and-online-evaluation) on 5% of searches, then all, with the old index kept a week to [go back](wiki:retraining-and-rollout#going-back).

> **More detail.**
>
> - "Towards Backward-Compatible Representation Learning" makes new vectors comparable with old ones, so old images need not be embedded again (2020).

### Nothing close enough

![Test photos: at a threshold of 0.69 on the best cosine, 94.5% of photos of things Settlewood sells get results, and 5.5% of photos of other things](visuals/visual-nothing.json)

A search always finds a nearest vector. Under a threshold on the best cosine, say "nothing close" and offer text search. 0.69, chosen on validation photos, keeps results for 95 in 100 sold things.

- **On test photos**: 94.5% of sold things get results, and 5.5% of the others.

> **More detail.**
>
> - Over other seeds, 4 to 11 in 100 other things get results, 7 in the middle: 5.5 is on the low side.

### The whole design

![The whole design: each search goes through the embedding model and the index of what is in stock, and is ranked again; new products are added as they arrive; labelled pairs train the next model](visuals/visual-design.json)

A crop, a vector, an index of what is in stock, a ranking again by full vectors, and a threshold for "nothing close".

> **More detail.**
>
> - **What to say in order**: what similar means, pairs, the contrastive loss and hard negatives, shoppers' photos and crops, recall@k, bytes, the index and ranking again, the 200 ms, a new index for a new model, nothing close.
> - **Expect a follow-up on a room photo**: detect every object, and let the shopper tap the one to search.
> - **Expect a follow-up on cost**: more probes find more and take longer; recall against exact search says what it buys.
