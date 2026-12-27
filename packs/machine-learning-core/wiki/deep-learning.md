+++
title = "Deep learning"
topics = ["Deep learning"]
overview = "Networks of simple units in layers: what they compute, how they learn, and photos and sequences"
+++

![A network: three measures of an apple go in, through two hidden layers of three neurons, to a chance for export, shop and juice](visuals/deep-network.json)

Deep learning trains networks of many layers. They learn their own features from raw numbers, such as the pixels of a photo or a run of readings, where a classical model needs the features worked out first.

- **What a network computes**, and how it learns its weights.
- **Training a deep one**: optimizers, and what keeps its gradients usable.
- **Photos and sequences**: convolutional networks, networks trained elsewhere, and recurrent networks.

> **More detail.**
>
> - On tables of numbers and names, boosted trees are often as good, and cheaper to train, as [Classical models](wiki:classical-models) shows.
> - The lessons name PyTorch and scikit-learn as examples. You can follow each without them.

## The company in these lessons

![Pomwick's numbers: 1 million apple photos a day, 600,000 export grade, and 60,000 photos graded by people](visuals/deep-pomwick.json)

**Pomwick** is a made-up packhouse: it washes, sorts and packs the apples of the orchards around it. Its numbers are assumptions.

- **Each apple** on the line gets one photo, 64 × 64 pixels in colour, and 8 measures, such as its sugar and firmness.
- **Three grades**: export, shop and juice, for 6, 3 and 1 apple in 10.
- **Cold rooms**: 12 of them, each reading its temperature every 10 minutes.

> **More detail.**
>
> - In season, 1 million apples a day go through, 600,000 of them export grade. Graders have labelled 60,000 photos by hand, and a new variety comes with only 300.
> - For long storage, buyers want 13 °Brix of sugar and 7 kg of firmness. A cold room is kept near 1 °C, which is 144 readings a day.

## The lessons of Deep learning

- [Neural networks](wiki:neural-networks): what a neuron and a layer compute, why a network needs activations, and its last layer for each kind of answer.
- [Backpropagation](wiki:backpropagation): how one pass back gives the gradient of every weight, and what training keeps in memory.
- [Optimizers and learning rates](wiki:optimizers): momentum, Adam and AdamW, a schedule, reading a loss curve, and what a bigger batch changes.
- [Training deep networks](wiki:training-deep-networks): vanishing and exploding gradients, starting weights, normalisation, residual connections, dropout, clipping, and what to check when a loss won't go down.
- [Convolutional networks](wiki:convolutional-networks): what a filter and a pooling layer compute, the size of a map, and which ends a body can have.
- [Transfer learning and little data](wiki:transfer-learning): starting from a network trained elsewhere, freezing and thawing it, and augmenting few photos.
- [Sequences and recurrent networks](wiki:recurrent-networks): a state carried over steps, why its memory fades, the gates of an LSTM, and forecasting against a baseline.
