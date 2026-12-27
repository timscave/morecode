+++
title = "Gradient descent"
topics = ["Foundations"]
order = 3
+++

![A ball on the loss curve of w takes five steps from w = 0: each is the learning rate times the slope, so the steps shrink as the curve flattens](visuals/descent-ball.json)

**Gradient descent** fits a model in small steps. The loss, a mean squared error in euros squared on the ten bikes the line is fitted to, has a slope at the weight w. w moves against it, by the learning rate η times the slope. Here b stays 640, so the loss is a curve of w alone.

- **Slope**: how fast the loss rises as w rises. At w = 0 it is +3,114.
- **Step**: η times the slope, in the direction that lowers the loss.
- **Stop**: when the slope is near 0 and the loss no longer falls. The steps shrink on the way there.

> **More detail.**
>
> - The line of [linear regression](wiki:linear-regression) has a formula, so it needs no steps. Descent is for models that have none, such as neural networks, and for data too large for the formula.
> - This loss is a single bowl, so, when η is small enough, descent finds its one bottom. The loss of a neural network is not, and descent may stop elsewhere.

## The learning rate

![Three learning rates from the same start: 0.001 is still far after 10 steps, 0.01 is at the bottom after 4, and 0.03 jumps across it and climbs](visuals/descent-rates.json)

η is chosen before training, not learned. Too small, and training takes very many steps. Too large, and a step goes past the bottom to a point that is higher than the one it left.

- **η = 0.001**: after 10 steps the loss is 18,587, from 71,955.
- **η = 0.01**: after 4 steps it is 1,896, near the bottom, 1,890.
- **η = 0.03**: after 5 steps it is 147,645. Each step lands further out.

> **More detail.**
>
> - For this loss with b at 640, so for w alone, any η above about 0.029 diverges: a step then overshoots by more than the distance it began from.
> - A good η at the start may be too large near the bottom. Changing η as training goes is [a later lesson](wiki:optimizers#warm-up-then-a-cosine).

## The slope of the loss

![At w = 0 the ten bikes are all predicted too high, the slope of the loss is +3,114, and the step is 0.01 times that, 31.1, towards smaller w](visuals/descent-gradient.json)

The slope of the line's loss is built from the errors. Each bike's error is multiplied by its age, so a bike that is far off and old pulls hardest. The mean of these, twice, is the slope.

$$
\text{slope} = \frac{2}{n} \sum_{i=1}^{n} (ŷ_i - y_i)\, x_i
$$

Here n is how many bikes there are, ŷᵢ − yᵢ is the error for bike i, and xᵢ is its age. The step then changes w:

$$
w ← w - η \times \text{slope}
$$

Here ← means "becomes", and η is the learning rate.

> **More detail.**
>
> - The word for this slope is the **gradient**. With many weights it is a list of slopes, one for each, and every weight takes its own step.
> - The bias b has a slope too, the mean of twice the error. With both, a step moves w and b together.
> - At w = 0 the ten errors run from +70 to +525, all above, so the slope is positive and w must fall.

## All the bikes, one, or a batch

![With all 60 bikes in a step, w goes straight to −45; with 1 bike it wanders; with a batch of 32 it is nearly steady](visuals/descent-batches.json)

The slope above reads every bike. A step may read fewer, chosen at random: the slope is rougher, but it points downhill on average, and the step is far cheaper. The sample here is 60 sold bikes, with the same best line.

- **All 60**: the same w always gives the same slope, with no chance in it. 40 steps read 2,400 bikes.
- **1 bike**: each slope is that bike's alone. 40 steps read 40 bikes, and w wanders.
- **A batch of 32**: close to the full slope. 40 steps read 1,280 bikes.

> **More detail.**
>
> - In books, "batch gradient descent" is the all-data kind, and "stochastic" the one-bike kind. In deep learning a "batch" is the few examples one step reads.
> - The 60 bikes are assumed. Their best line is −45 and 640, as for the ten, and the mean squared error there is 1,431.
> - How much a step wanders over 40 steps is checked on 40 seeds in the picture's source, not just the one drawn.

## Features on different scales

![The same descent on the ten ages as they are and on the ages standardised: the plain run jumps back and forth across a narrow valley, the other goes straight to the bottom](visuals/descent-scale.json)

A step of 1 in w moves every prediction by up to 11 euros, one of 1 in b by 1 euro. So the loss is steep in w and flat in b: a long, narrow valley. The biggest safe η is set by the steep side, and b crawls.

- **The ages as they are**: η = 0.025, close to the limit, 0.028 for w and b together. After 100 steps the loss is 9,101.
- **The ages [standardised](wiki:features#standardising-features)**: η = 0.4. After 10 steps it is 1,890.
- **The same data and the same loss.** Only the numbers fed in changed.

> **More detail.**
>
> - The plain run's 0.025 is close to its largest, 0.028. The standardised run could take up to 1, so the comparison is not unfair to the plain one.
> - Two things make the valley: the ages' mean is 5, not 0, and they run to 11 beside a bias that is always 1. Standardising takes away both.
> - Standardised, w means euros for each spread of age, and the rings are drawn back in plain-age units.

## Epoch, batch and step

![Steps in one epoch: 60 bikes at 32 a step take 2 steps, the last with 28 bikes; 6,000 bikes at 32 take 188, the last with 16](visuals/descent-epoch.json)

A **step** changes the weights once. A **batch** is the bikes one step reads. An **epoch** is one pass over all the bikes. Steps in an epoch are the bikes divided by the batch size, rounded up, so the last batch may be short.

- **60 bikes, 32 a step**: 2 steps, with 32 and 28 bikes.
- **6,000 bikes, 32 a step**: 6,000 ÷ 32 is 187.5, so 188 steps: 187 of 32 and one of 16.
- **Each epoch** the bikes are usually shuffled, so the batches are not the same.

> **More detail.**
>
> - A data loader may also drop a short last batch. PyTorch's `DataLoader` keeps it unless `drop_last=True`; then 6,000 bikes make 187 steps.
> - Training for 10 epochs of 188 steps is 1,880 steps.
