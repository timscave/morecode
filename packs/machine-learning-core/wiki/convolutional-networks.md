+++
title = "Convolutional networks"
topics = ["Deep learning"]
order = 5
+++

![A 3 × 3 filter slides over a 5 × 5 patch of a photo, where each number says how brown a pixel is, and at each place the nine products add up: 16 or 17 where the skin meets the bruise](visuals/conv-slide.json)

A **convolutional layer** slides a small grid of weights, a **filter**, over a photo, and at each place adds up the products of the numbers under it and the filter's. [Pomwick](wiki:deep-learning#the-company-in-these-lessons)'s photos are 64 × 64 pixels in 3 colours.

- **This filter** is −1, 0 and 1 in every row: it adds up how much browner the right of its window is than the left.
- **Its output** is 16 or 17 where the skin meets the bruise, and 1 or 2 elsewhere: the filter found an edge.
- **In a network** the filter's numbers are weights found by training, so the network picks the edges and colours worth finding.
- **The name**: libraries do not flip the filter, which strictly makes this a cross-correlation. Flipped, this filter gives the same numbers with their signs changed.

> **More detail.**
>
> - The patch is made up: 5 × 5 numbers for how brown each pixel is, from 0 for clean skin to 9. With no padding, the output is 3 × 3.
> - Shift the photo one pixel and the output shifts with it, with the same numbers (for a step of 1, away from the edges): a convolution is **translation equivariant**.
> - Each filter is followed by an activation such as ReLU, as in [Neural networks](wiki:neural-networks).

## The same weights everywhere

![On a 3 × 3 photo a dense layer has 36 weights, a 2 × 2 filter's 4 numbers in 4 places and 0 elsewhere; on Pomwick's photo, 196,608 weights against 432](visuals/conv-weights.json)

A [dense layer](wiki:neural-networks#counting-the-parameters) gives every pixel its own weight for every neuron. A convolution is such a layer with most weights 0 and the rest one filter, repeated at each place. It has far fewer weights, which work anywhere on the photo.

- **A 3 × 3 photo** and a 2 × 2 filter: the dense layer for four outputs has 36 weights, 16 not 0, and those 16 are only 4 different numbers: the filter's.
- **Pomwick's photo**: 16 dense neurons have 12,288 × 16 = 196,608 weights.
- **16 filters** of 3 × 3 over 3 colours have 16 × 27 = 432: each is used at every place.
- **Biases**: 16 more for each layer, so 196,624 and 448.

> **More detail.**
>
> - With padding of 1, the 16 filters write 16 maps of 64 × 64 = 4,096 numbers each, 65,536 in all. A dense layer with that many outputs would have 805,306,368 weights, and do as many multiplications.
> - The 16-neuron dense layer has only 16 outputs, so it does fewer multiplications than the convolution: 196,608 against 1,769,472. For the same outputs, the convolution does fewer.
> - A layer has (k × k × channels in + 1) × filters parameters: (3 × 3 × 3 + 1) × 16 = 448.

## Padding, stride and the size that comes out

![On a 64 × 64 photo a 3 × 3 filter writes 62 × 62 with no padding, 64 × 64 with padding 1, and 32 × 32 with padding 1 and a step of 2](visuals/conv-size.json)

Without padding a filter fits in fewer places than the photo has pixels, so each map is smaller. **Padding** adds a border of 0s, and the **stride** is how far the filter moves each time.

$$
\left\lfloor \frac{n + 2p - k}{s} \right\rfloor + 1
$$

Here n is the photo's width in pixels, p the padding on each side, k the filter's width and s the stride; ⌊ ⌋ rounds down. The result is the width of the map.

- **No padding, stride 1**: 64 − 3 + 1 = 62 with a 3 × 3 filter, 60 with 5 × 5.
- **Padding (k − 1) / 2** keeps the size at stride 1 when k is odd: 1 for 3 × 3, 2 for 5 × 5.
- **Stride 2** halves it: 64 becomes 32 with padding 1, from either filter with its own padding.
- **Rounding down**: with no padding and stride 2 the width is 31, and the last column of pixels is never under the filter.

> **More detail.**
>
> - Without padding, the places of a 3-wide filter at stride 2 start at the 1st pixel, the 3rd, … the 61st, and the last covers the 61st to the 63rd of the 64.
> - The source counts the places by sliding, and checks each with the formula.

## Pooling

![A 6 × 6 map of edge strengths shrinks to 3 × 3 by keeping the strongest number of each 2 × 2 block; the strongest moved one cell left leaves it unchanged, one cell right changes it](visuals/conv-pool.json)

**Max pooling** replaces each block of a map by its strongest number. It has no weights, and 2 × 2 blocks with a step of 2 halve the width: 64 becomes 32. A strong edge anywhere in a block still shows.

- **A quarter of the numbers**: 6 × 6 = 36 become 3 × 3 = 9.
- **The convolution before it** is equivariant: move the photo and its map moves too.
- **Pooling adds some invariance**: the pooled map is the same when the strongest number moves inside its block, and changes when it crosses into the next.
- **It holds for small shifts only**, and not for every one.

> **More detail.**
>
> - Average pooling takes the mean of each block instead. Some networks halve the map with a convolution of stride 2, which has weights.
> - Pooling over a whole map, **global pooling**, leaves one number for each map and drops where it was.

## What deeper layers see

![Three drawings: a first layer's neuron sees 3 × 3 pixels and tends to find an edge, a second 8 × 8 and a corner, a third 18 × 18 and a spot such as a bruise](visuals/conv-layers.json)

Each neuron sees only a window of the photo, its **receptive field**. It grows with depth, because a later neuron combines what earlier ones found.

- **Conv 1** sees 3 × 3 pixels of the 64 × 64 photo. After pooling and a second convolution, 8 × 8. After pooling again and a third, 18 × 18. The drawings are not to scale.
- **The patterns are a drawing**, not what Pomwick's layers show: in networks trained on photos, early layers often respond to edges and colours, and later ones to parts.
- **A tendency**, not a rule: what a layer responds to depends on the network and its data.

> **More detail.**
>
> - The sizes are worked out in the picture's source by raising one pixel of a row through the layers (3-wide filters, padding 1, pooling over 2) and seeing which ones change the middle neuron.
> - Counting the pooling layers too, the sizes are 3, 4, 8, 10 and 18.

## Classify, detect, segment

![The same photo patch with a bruise: classify gives one grade for all of it, detect a box around the bruise, segment a label for each pixel](visuals/conv-tasks.json)

The layers up to the last, the **body**, can feed different ends. What changes is the question: one answer for the photo, a box for each thing, or a label for each pixel.

- **Classify**: one grade for the photo, 3 numbers, as in [the last layer](wiki:neural-networks#the-last-layer-and-the-loss).
- **Detect**: a box (where it is and how large) and a grade for each thing found, however many there are.
- **Segment**: a label for each pixel, 4,096 on a 64 × 64 photo, so it says which pixels are bruise.
- **A body** trained to classify is often reused for the other two, with a different end.

> **More detail.**
>
> - Pooling has shrunk the map by the end of the body, so a segmentation network brings it back to the size of the photo with layers that enlarge it.
> - Pomwick grades the whole apple, so one answer per photo is enough. A box or a mask is worth it where the bruise's size or place matters.

## A convolutional network or a vision transformer

![The vision transformer's paper: pre-trained on 303 million images it reaches 87.76% on ImageNet against 87.54% for BiT-L, a ResNet152x4; on 14 million, 85.30%](visuals/conv-vit.json)

A **vision transformer** cuts the photo into patches and reads them as a sequence with [attention](wiki:attention). It has no built-in sense of nearby pixels and of one filter at every place, which a convolution has, so it needs more data to learn them.

- **Patches**: a 64 × 64 photo in 16 × 16 pixel patches is 16 patches of 768 numbers each.
- **Less data**: on ImageNet alone, 1.3 million photos, the paper found them a few points below ResNets of comparable size.
- **More data**: pre-trained on 303 million images, its ViT-L/16 got 87.76% on ImageNet against 87.54% for BiT-L, a ResNet152x4. On 14 million: 85.30%.
- **Pomwick** has 60,000 labelled photos, and 300 of a new variety: a convolutional network is the usual start.

> **More detail.**
>
> - The paper is "An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale". Its 303 million images (JFT-300M) are not public.
> - The accuracies are ImageNet top-1 after fine-tuning on ImageNet, its Table 2, which has no ResNet pre-trained on 14 million. The patches also get position numbers, as attention alone has no order.
