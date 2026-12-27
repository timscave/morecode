+++
title = "Optimizers and learning rates"
topics = ["Deep learning"]
order = 3
+++

![Plain steps bounce across a narrow valley or creep along it, and steps with momentum swing but cover the valley's floor much faster: after 100 steps the losses are 0.0043, 0.0122 and 0.0002](visuals/optim-valley.json)

An **optimizer** turns gradients into steps. Here two weights, w₁ on an apple's width and w₂ on its height, share a loss with a narrow valley, as two measures that move together give. Every run starts at w = (−1, 3), where the loss is 0.52.

$$
v ← βv + g, \qquad w ← w - ηv
$$

Here g is the gradient, v the velocity, a running sum of gradients that fades by β at each step (0.9 here), and η the learning rate.

- **Plain steps**: η times the gradient. A big η bounces across the valley, and a small one creeps along it.
- **Momentum**: steps follow the velocity. Pushes along the floor add up, and swings across partly cancel.
- **Not at once**: it swings too, so at 12 steps its loss is the highest of the three.

> **More detail.**
>
> - The loss is ½ (Δ₁² + 0.99 Δ₁Δ₂ + 0.25 Δ₂²), where Δ is w minus (1, 1) and the second measure has half the spread of the first. Made up, so that every step can be checked by hand.
> - This is PyTorch's form of momentum, with no 1 − β: a gradient that stays g gives steps of η g / (1 − β), ten times as long at β = 0.9. In the other common form, v ← βv + (1 − β) g, the same η gives steps ten times shorter.

## Adam: a step for each weight

![The first step of each optimizer from the same start, and the loss after 100 steps with each one's best rate: plain 0.0064, momentum 0.0000042, RMSProp 0.0034, Adam 0.000055](visuals/optim-adam.json)

**RMSProp** and **Adam** divide each weight's step by a running size of its own gradient, so a weight with small gradients still moves. Adam adds momentum, and a correction for its first steps.

$$
w ← w - η \frac{\hat{m}}{\sqrt{\hat{v}} + ε}
$$

Here m̂ is a running average of the gradient, v̂ one of its square, both corrected for the first steps, and ε a tiny number (10⁻⁸) that keeps the division safe.

- **First step**: m̂ = g and v̂ = g², so each weight moves η, which is 0.5 above, though their gradients are −1.01 and −0.49.
- **RMSProp's first step**: 1.58 for both, 3.16 η, as it has no correction.
- **The size of η**: the units of the weight. A loss 100 times as large gives Adam the same path, and plain steps 100 times as long.
- **Which is best**: each rate came from the same list by the same rule. On this bowl momentum and Adam end far lower than the others; a two-weight loss does not say which is best on a network.

> **More detail.**
>
> - m ← 0.9 m + 0.1 g and v ← 0.999 v + 0.001 g². Both start at 0, so they are too small at first: m̂ = m / (1 − 0.9ᵗ) and v̂ = v / (1 − 0.999ᵗ) on step t. On step 1 that gives m̂ = g and v̂ = g².
> - Adam's step is about η or less. Its paper bounds it by η, or by 3.16 η for the default 0.9 and 0.999 when a gradient was 0 until now.
> - RMSProp here has a decay of 0.9, momentum 0.9 and Adam 0.9 and 0.999; the rates tried are 0.001, 0.002, 0.005, 0.01 up to 5 and 10.

## Weight decay in Adam and AdamW

![Two weights start at 1. With L2 added to Adam's gradient, a falls to 0.224 whatever λ is; AdamW takes 0.905 and 0.990 for λ 0.1 and 0.01, and b, with a large gradient, loses 0.02 with L2 and 0.1 with AdamW](visuals/optim-decay.json)

**L2** adds λw to the loss's gradient, and Adam then divides it by the gradient's size. **Weight decay** in **AdamW** takes the share ηλ off the weight itself, apart from the gradient. They are not the same in Adam.

- **No gradient from the loss (a)**: with L2 each step is about η, so a is 0.224 after 100 steps for λ = 0.1 and 0.01 alike.
- **AdamW (a)**: each step multiplies by 1 − ηλ: 0.905 and 0.990.
- **A large gradient (b)**: L2's pull is divided by about 5: b ends at 0.998, against 1.018 with no decay, and at 0.921 with AdamW.
- **In PyTorch**: `Adam(weight_decay=λ)` is the L2 kind, 0 by default; `AdamW(weight_decay=λ)` is the other, 0.01 by default.

> **More detail.**
>
> - In plain gradient descent the two are one rule: w − η (g + λw) is (1 − ηλ) w − η g. Adam's division is what separates them.
> - The gradients of a are 0, and those of b +5 and −5 in turn: made up, to give b a large gradient.
> - Both runs use η = 0.01 and β = 0.9, 0.999.

## Warm-up, then a cosine

![The learning rate over 15,000 steps: it rises from 0 to 0.001 in 500 steps, then falls along a cosine, to 0.0005 at step 7,750 and to 0 at step 15,000](visuals/optim-schedule.json)

A **schedule** changes η as training goes. **Warm-up** starts it near 0 and raises it over the first steps. A **cosine** then takes it down to 0 along half a wave: slow at first, fastest in the middle, slow at the end.

- **The run**: 48,000 training photos, a batch of 64: 750 steps an epoch, 15,000 in 20 epochs.
- **Warm-up**: 500 steps in a straight line to η = 0.001.
- **The cosine**: 0.0005 halfway through the rest, step 7,750, and 0 on step 15,000.
- **Why warm up**: the first gradients come from a random network, and Adam's averages come from few batches. It is common practice, not a rule.

> **More detail.**
>
> - From step 500 on, η = 0.001 × (1 + cos(π × (step − 500) / 14,500)) / 2.
> - 48,000 of the 60,000 labelled photos are assumed to be for training. Their size and the number of epochs are made up.

## Too low, too high, about right

![The training loss of one network with η = 0.005, 0.5 and 20: the first falls to 0.201, the second to 0.001 and the third jumps to 2.471 and stays, with the loss after 2,000 steps from 20 starts beside them](visuals/optim-rates.json)

The first thing to read about η is the training loss against the step. Too low, it falls slowly. Too high, it jumps up, or never settles. This network has 8 hidden neurons and the 40 apples of [Neural networks](wiki:neural-networks).

- **η = 0.005**: from 2.26 to 0.201 after 2,000 steps, still falling. From 20 starts, 0.14 to 0.36.
- **η = 0.5**: 0.001. From 20 starts, 0.001 to 0.002.
- **η = 20**: the first steps push the loss up to 2.47, with every neuron off for all 40 apples, so no gradient is left. The loss rose in 16 of 20 starts.

> **More detail.**
>
> - These are losses on the training apples, so they say how fast the optimizer works, not how well the network does on other apples. η is chosen on validation data.
> - From 0.005 to 20 is a factor of 4,000: rates between them were not drawn.

## A bigger batch

![One epoch of 48,000 photos takes 3,000 steps at a batch of 16, 750 at 64, 188 at 256 and 47 at 1,024, and keeps 688 to 44,032 numbers; the spread of a gradient falls from 0.148 to 0.019](visuals/optim-batch.json)

A batch's gradient is a mean over its photos, so a bigger batch varies less from one batch to the next, takes fewer steps over the data, and keeps more in memory. All three are measured here.

- **Steadier**: 4 times the photos, about half the spread: 0.148, 0.078, 0.037, 0.019 for batches of 16, 64, 256, 1,024.
- **Fewer steps**: an epoch is the photos divided by the batch, rounded up: 3,000, 750, 188, 47.
- **More memory**: training keeps 43 numbers for each photo, as in [Backpropagation](wiki:backpropagation#what-training-keeps): 688 to 44,032.

> **More detail.**
>
> - With the same η, a bigger batch moves the weights less over one epoch, as it takes fewer steps. Raising η with the batch is common, up to a size, and goes with warm-up; no rule is exact.
> - The spread is that of the output bias's gradient at a random start of the 8-neuron network, on 48,000 made-up apples, in 1,000 batches of each size.
