+++
title = "Design visual search"
topics = ["Case studies"]
order = 5
+++

![Priya's photo of a chair: the chair is found and cropped, made a vector of 256 numbers, searched among 50 million images, and the Arlo oak chair comes first, in stock](visuals/visual-search.json)

**Settlewood** is a made-up online furniture shop: 5 million products from 20,000 sellers, with 50 million studio photos. Shoppers send it 300,000 photos a day, and it has 200 ms to show the closest products it sells. Its numbers are assumptions.

## Problem framing

![Three meanings of similar: the same product, the same style, or what people buy after looking, with where their pairs come from and what each costs](visuals/visual-similar.json)

Ask first what "similar" means: each meaning needs other pairs to learn from, and fails in its own way.

- **The same product** first: the chair in the photo, if Settlewood sells it.
- **The same style** next: other oak chairs, when it doesn't.
- **What people buy after looking** is left to the recommendations, which learn from what they showed.
- **Out of scope**: text search, and photos of a whole room; ask if they're in.

> **More detail.**
>
> - Good questions: is it one object or a room? Is a near copy from another seller the same product? Must out-of-stock products show?

## Metrics

![Five labelled shoppers' photos: one finds its product first and three in the first ten, so recall@1 is 0.2 and recall@10 is 0.6](visuals/visual-recall.json)

Offline, measure on shoppers' photos with their products known, then let an A/B test say whether people buy more.

- **Recall@k**: the share of photos whose product is in the first k results, as in [measuring a search](wiki:vector-search#measuring-a-search). Its first screen shows 10.
- **Measured on shoppers' photos**: review photos kept aside, 2,000 of them, never on studio photos alone.
- **The A/B test**: products added to the basket for each photo search, orders within a week, and searches with no click.

> **More detail.**
>
> - Keep the test photos' products out of training, as in [the same seller on both sides](wiki:data-splits-and-leakage#the-same-seller-on-both-sides): the search must work on products it never trained on, since new ones arrive every day.
> - Count by category too: chairs can be good while lamps fail.

## Data and features

![Pairs of two studio photos of one product are many and clean, a review photo with the product bought is real but rarer, and a click after a search follows what was shown](visuals/visual-pairs.json)

A pair is two photos of one product. The model learns to put them close, and photos of other products far.

- **Two studio photos of one product**: 5 million products with 10 photos each, labelled for free. No room and no clutter.
- **A review photo with the product bought**: 1.2 million (assumed), taken in real rooms.
- **A click after a search**: 60,000 a day, but only on what was shown, a [feedback loop](wiki:retraining-and-rollout#a-model-that-learns-from-what-it-showed).

## Model

![A batch of 4 pairs: cosines, then a softmax of each row; at τ = 1 the right one gets 0.35 and the mean loss is 1.01, at τ = 0.1 the loss is 0.15, most of it the two oak chairs](visuals/visual-loss.json)

First, a [pretrained network](wiki:transfer-learning)'s features and exact search. Then the same network trained on Settlewood's pairs with a **contrastive loss**: in each batch, each photo should pick its partner among all the others.

$$
L = -\log \frac{e^{s_{+} / τ}}{\sum_{j} e^{s_{j} / τ}}
$$

Here sⱼ is the cosine of a shopper's photo with studio photo j of the batch, s₊ the one of its own product, and τ the **temperature**.

- **A small τ** sharpens the softmax: at 0.1 the easy pairs are done and the loss comes from what looks alike.
- **The vector** is 256 numbers of length 1, compared by [cosine](wiki:tokens-and-embeddings#comparing-two-vectors).
- **What the shopper sees**: products ranked by cosine, or "nothing close" under a threshold, [below](#nothing-close-enough).

> **More detail.**
>
> - The cosines are made up; the loss and chances are computed from them. The batch's other photos are its negatives, so larger batches give more.
> - Trained on pairs of products kept out of the 2,000 test photos, and compared with the last model on those photos.
> - The SimCLR paper found 0.1 the best of the temperatures it tried, from 0.05 to 1 (2020). CLIP learns its temperature, from 0.07 (2021).

## Serving and monitoring

![Settlewood's 200 ms: 40 of network, 30 to find and crop, 40 for the embedding, 40 for the index, 15 for filters, 15 for the page, and 20 to spare](visuals/visual-budget.json)

The parts of the 200 ms add up. The embedding runs on a GPU in batches, as in [one at a time, or in batches](wiki:model-serving#one-at-a-time-or-in-batches).

- **New products**: embedded when they arrive and added to the index within an hour.
- **[Watched](wiki:monitoring-and-drift)**: clicks per search, the share told "nothing close", and the time, by category.
- **[Trained again](wiki:retraining-and-rollout#when-to-train-again)** every few months: each new model means a new index.

## Deep dives

### Pairs, temperature and false negatives

![The shopper's photo of the Arlo chair at τ = 0.1: random negatives give a loss of 0.002, other oak chairs 0.51, and the same chair from a second seller 0.91](visuals/visual-negatives.json)

Random negatives are too easy to teach anything. **Hard negatives**, other oak chairs, teach what sets the Arlo apart.

- **Hard negatives**: put products of one category in a batch, or the nearest ones found by the last model.
- **False negatives**: S-88310 is the Arlo chair from a second seller, counted as another product. The loss pushes the two apart.
- **The fix**: merge duplicates by the maker's code or a near-identical photo first.

### A kitchen photo against a studio photo

![Made-up vectors, 200 photos: recall@10 1.00 with studio photos, 0.38 with kitchen photos, 0.78 cropped and 0.86 cropped with changed training photos](visuals/visual-kitchen.json)

The shop has studio photos; shoppers send a kitchen with a chair in it.

- **Measured on studio photos**, recall@10 is 1.00: it says nothing about shoppers.
- **Find the object first**: a [detector](wiki:convolutional-networks#classify-detect-segment) draws a box, and the crop is searched.
- **Change the training photos**: crops, other light, rooms pasted behind, as in [augmentation](wiki:transfer-learning#augmentation).

> **More detail.**
>
> - The vectors are made up: a photo's vector is its product's plus its background's. How much a crop and changed photos remove is assumed. Over 100 seeds the middle results are 1.00, 0.39, 0.78 and 0.85.
> - The paper "Visual Discovery at Pinterest" describes object detection on the photo first, then a search with the object's features (2017).

### Fifty million images in 200 ms

![50 million vectors of 256 numbers: 51.2 GB as 4-byte numbers, 25.6 GB as 2-byte ones, and 3.6 GB as 64-byte codes with an 8-byte id](visuals/visual-bytes.json)

Exact search over 50 million vectors doesn't fit in 40 ms. [IVF with probes](wiki:vector-search#searching-a-few-lists), with vectors compressed to codes, fits in one server's memory.

- **The index** returns the 200 nearest images, grouped into products: several photos of one product count once.
- **Recall@200 against exact search** is measured on shoppers' photos and tuned with the probes, as in [recall against speed](wiki:vector-search#recall-against-speed).
- **Filters** (in stock, a price) apply during the search, as in [filters](wiki:vector-search#filters-updates-and-deletes): after it, few may be left.

### A new model makes every vector useless

![Assumed: 3.5 hours to embed 50 million images again on 4 GPUs, 1 hour to build the index, two indexes of 3.6 GB side by side, then 5% of searches, then all](visuals/visual-reindex.json)

A new model's vectors can't be compared with the old ones: every image is embedded again, into a second index.

- **Embed again**: 50 million at 4,000 images a second (assumed) is 3.5 hours.
- **New products meanwhile**: about 9,300 images, embedded by both models.
- **Switch in steps**: an [A/B test](wiki:offline-and-online-evaluation) on 5% of searches, then all. Keep the old index a week to [go back](wiki:retraining-and-rollout#going-back).

> **More detail.**
>
> - "Towards Backward-Compatible Representation Learning" trains a new model whose vectors can be compared with the old ones, so the old images need not be embedded again (2020).

### Nothing close enough

![Test photos: at a threshold of 0.69 on the best cosine, 94.5% of photos of things Settlewood sells get results, and 5.5% of photos of other things](visuals/visual-nothing.json)

A search always finds a nearest vector. Under a threshold on the best cosine, say "nothing close" and offer a text search.

- **Chosen on validation photos** to keep results for 95 in 100 photos of what Settlewood sells: 0.69.
- **Measured on test photos**: 94.5 in 100 keep results, and 5.5 in 100 photos of other things still get some.

### The whole design

![The whole design: each search goes through the embedding model and the index with stock and price filters; new products are added as they arrive; labelled pairs train the next model](visuals/visual-design.json)

A crop, a vector, an approximate index with filters, and a threshold for "nothing close".

> **More detail.**
>
> - **What to say in order**: what similar means, pairs and where they come from, the contrastive loss and hard negatives, shoppers' photos and crops, recall@k, bytes and the index, the 200 ms, a new index for a new model, nothing close.
> - **Expect a follow-up on a room photo**: detect every object, and let the shopper tap the one to search.
> - **Expect a follow-up on cost**: more probes find more and take longer; recall against exact search says what it buys.
