+++
title = "Training deep networks"
topics = ["Deep learning"]
order = 4
+++

![A gradient shrinks by 0.25 for each layer of σ it goes back through: 0.0156 three layers back and 9.1 × 10⁻¹³ twenty back; a real stack of 20 sigmoid layers gives 1.9 × 10⁻¹³, and with ReLU and He weights 0.18](visuals/deep-vanish.json)

Going back, a gradient is multiplied at each layer by the slope of its activation and by its weights. With many layers the product can **vanish**, so the first layers barely learn, or **explode**.

σ's slope is at most 0.25, so each σ layer multiplies it by at most 0.25 from the slope alone, and then by its weights.

- **The bound**: with weights of 1 and σ at its steepest, 0.25 a layer: 0.0156 after 3, 9.1 × 10⁻¹³ after 20.
- **A real stack**: 20 layers of 16 neurons, σ, Xavier weights: 5.6 × 10⁻⁷ after 10, 1.9 × 10⁻¹³ after 20. From 50 starts, 20 back: 4 × 10⁻¹⁴ to 6 × 10⁻¹³.
- **With ReLU and He weights**: 0.30 and 0.18. From 50 starts, 20 back: median 0.18, but from 0.002 to 3.4.

> **More detail.**
>
> - ReLU's slope is 1 where a neuron is on and 0 where it is off, so the 0.25 is gone; what is left is the product of the weights, which can fade or grow, as the spread over starts shows.
> - Factors above 1 explode instead: 4 a layer gives 4²⁰ = 1.1 × 10¹² after 20. [Clipping](wiki:training-deep-networks#clipping-a-gradient) bounds such a gradient.
> - A recurrent network multiplies by the same factor at every step of time, so it fades the same way: see [Sequences and recurrent networks](wiki:recurrent-networks).
> - The apple's 8 measures are made up numbers of spread 1.

## Starting weights

![The size of the numbers a layer passes on, over 10 layers: with weights too small they fade, with He's for ReLU they stay near 0.7, too large they grow 4,000-fold; tanh's fade, stay near 0.2 with Xavier's, or sit at the top of the curve](visuals/deep-init.json)

Training starts from random weights. Their spread decides whether the numbers a layer passes on stay about the size of its inputs. **He** sets the spread to √(2 / inputs), for ReLU. **Xavier** sets it to √(2 / (inputs + outputs)), for tanh and, usually, σ.

- **Too small**: after 10 layers of 32, ReLU's numbers are 7 × 10⁻⁸ of the input's, tanh's 3 × 10⁻¹⁰. The gradient fades the same way.
- **He, for ReLU**: spread 0.25. Size 0.72 after 10 here, and 0.23 to 3.7 over 100 starts.
- **Xavier, for tanh**: 0.177. Size 0.22 after 10, and 0.17 to 0.31 over 100 starts.
- **Too large**: ReLU's reach 4,500; tanh's sit near 1, with a slope of 0.15 there instead of 0.95.

> **More detail.**
>
> - ReLU's numbers are 0 on one side, so half the squared size is lost at each layer, which is the 2 in He's rule.
> - The inputs have spread 1, and a batch of 20 goes through 10 layers of 32 neurons. The pictured start is one of 100; the numbers given are its median or its range.
> - A bias usually starts at 0. These weights are for a plain stack of dense layers.

## Normalising a layer's numbers

![A layer's output for 4 apples: batch normalisation takes each neuron's four numbers, h₁'s 2, 4, 4, 6 give −1.41, 0, 0, 1.41; layer normalisation takes one apple's three; predicting uses stored numbers](visuals/deep-norm.json)

**Normalising** gives a layer's numbers mean 0 and variance 1, then a learned scale and shift. Batch and layer normalisation differ in which numbers they average.

$$
y = γ \frac{x - \text{mean}}{\sqrt{\text{variance} + ε}} + β
$$

Here x is a number, mean and variance are those of its group, ε a tiny number that keeps the division safe, and γ and β are weights that the network learns, so that it can undo the normalising.

- **Batch normalisation, training**: a neuron's numbers over the batch, a column: h₁'s 2, 4, 4, 6 have mean 4 and variance 2.
- **Layer normalisation**: all the numbers of one apple in the layer, a row. It has no batch and no stored numbers, and acts the same when predicting.
- **Batch normalisation, predicting**: the mean and variance stored while training, a running average. In PyTorch each batch moves them 10% of the way, with `momentum` 0.1.

> **More detail.**
>
> - So in training an apple's numbers depend on the other apples in its batch; when predicting they don't. With a batch of 1, a column has variance 0, which leaves batch normalisation in training nothing to work with.
> - Variance here is the mean squared distance from the mean, as in training. The stored numbers 4.2, 2.9, 3.1 and 2.1, 2.3, 1.8 are made up, and the picture leaves out ε, γ and β.
> - What freezing a network does to its batch normalisation layers is in [Transfer learning](wiki:transfer-learning). Layer normalisation is what the transformer of a later lesson uses.

## A road around the layers

![A gradient 20 layers back: 3.9 × 10⁻¹⁴ in a plain stack of σ layers, and 1.4 with a residual connection, which adds each layer's input to its output](visuals/deep-residual.json)

A **residual connection** adds a layer's input to its output, so the gradient has two ways back: through the layer, and around it with a slope of 1. The two add.

$$
\text{out} = h + f(h)
$$

Here h is the layer's input and f(h) what the layer computes; out and h need the same size.

- **The same 20 layers**, with and without the road around: 3.9 × 10⁻¹⁴ against 1.40 for one apple.
- **From 50 starts**, 20 layers back: plain 2 × 10⁻¹⁴ to 7 × 10⁻¹³, residual 0.89 to 1.6.
- **It can grow** too: here it passes 1, so real networks pair it with normalising.

> **More detail.**
>
> - The first layer here is not residual, and the layers are the same in both stacks: σ and Xavier weights.
> - This is the idea of the paper *Deep Residual Learning for Image Recognition*, in which the layers inside are convolutional and use ReLU and batch normalisation.

## Dropout

![A layer of 6 neurons, with some off in each training step and the others times 2; the next neuron gets 5, then 8, and on average 5.99 against 6 with none off; predicting has none off](visuals/deep-dropout.json)

**Dropout** turns each neuron of a layer off with a chance p in every training step, and multiplies the rest by 1 / (1 − p), so that the next layer gets the same on average. When predicting, none are off and nothing is scaled.

- **p = 0.5**: three of 6 neurons are off in the first step, and the next neuron gets 5; in the next step 8.
- **On average** over 10,000 steps it gets 5.99, against 6 with none off: that is what times 2 is for.
- **Scaling in training** leaves predicting plain. The first form of dropout left training alone and scaled the weights by 1 − p when predicting.
- **The aim**: no neuron can count on one particular neighbour being there.

> **More detail.**
>
> - The numbers and the 6 neurons are made up. A new random choice is made in every training step.
> - Off neurons have no gradient in that step.

## Does dropout help?

![Wrong answers of one network trained on 30 apples: 22.3% on 3,000 test apples without dropout and 21.0% with p = 0.2, the p that was lowest on 300 validation apples](visuals/deep-dropout-test.json)

Dropout is a way to fight overfitting, so whether it helps is measured, and p is chosen on validation data, not on the test data. Here it helps a little.

- **Chosen on validation**: of none, 0.2 and 0.5, the median share wrong over 20 starts is 21.5%, 20.5% and 21.2%. So p = 0.2.
- **Reported once on test**: 22.3% without, 21.0% with p = 0.2, lower in 15 of the 20 starts.
- **A small gain**: a perfect rule is wrong on 1 apple in 10 here, as the labels are noisy.

> **More detail.**
>
> - Each start has its own 30 training apples, 300 validation apples and 3,000 test apples, made up: an apple kept well with chance 0.9 within 1.2 units of the target and 0.1 beyond.
> - 32 ReLU neurons, 1,500 steps of gradient descent on all 30 apples. Three values of p is a small grid.
> - Early stopping, another way to fight overfitting, is in [Regularization](wiki:regularization).

## Clipping a gradient

![The gradient (3, 4), norm 5, clipped by norm to (0.6, 0.8) in the same direction, and clipped by value to (1, 1), which points another way](visuals/deep-clip.json)

A rare batch can give a gradient far larger than usual, and one step on it can undo much of training. **Clipping by norm** scales the whole gradient down when its norm is over a limit, and keeps its direction.

- **The gradient (3, 4)** has norm 5, from a made-up bruised batch; most give a norm near 1.
- **Clipped by norm** to 1: times 1 / 5, so (0.6, 0.8), still 53.1° up.
- **Clipped by value** to ±1 each: (1, 1), at 45°: the step goes another way.
- **A gradient below the limit** is left alone. The norm is taken over all the network's gradients together.

> **More detail.**
>
> - The rule is g ← g × min(1, c / norm of g), with c the limit. Find c by looking at the norms of real batches.
> - Clipping bounds one step. It does not fix a network whose gradients are large at every step. It is the usual remedy for the explosion in [recurrent networks](wiki:recurrent-networks).

## A loss that won't go down

![A loss that won't go down: check the data, the first loss, one small batch, the rate, the gradients, in that order; the first loss for 3 grades is 1.10 with a third each and 0.90 with the shares 6, 3 and 1 in 10](visuals/deep-checklist.json)

Check the cheap causes first, one by one. Many are a bug in the data or the code, or a rate that is far off, rather than a network that is too small.

- **The data and labels**: look at a batch with its labels. A photo and a label that don't belong together can't be learned.
- **The first loss**: for 3 grades, 1.10 if each gets a third, 0.90 if it knows the shares. A first loss far above 1.10 means confident, wrong outputs at the start.
- **One small batch**: train on 16 photos only. The loss should fall close to 0. If not, suspect the code, the rate or a network too small.
- **The rate and the gradients**: try η ten times up and down, and print each layer's gradient norm: 0, NaN or very large points to dead neurons, a bad rate or a bug.

> **More detail.**
>
> - A loss that falls on training photos but not on validation photos is overfitting, a different problem: see [Overfitting, bias and variance](wiki:overfitting).
> - The numbers are the natural log of the log loss; with a base 2 log they would differ.
