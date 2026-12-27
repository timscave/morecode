+++
title = "Backpropagation"
topics = ["Deep learning"]
order = 2
+++

![Apple 118 goes through a network of two ReLU neurons and one output: h₁ = 1, h₂ = 2, ŷ = 0.5, and a log loss of 0.693](visuals/backprop-forward.json)

**Backpropagation** works out, for every weight of a network, how the loss changes when that weight moves: its **gradient**. Gradient descent then moves each weight a little the other way. It starts from the **forward pass**: one apple through the network, up to its loss.

- **Apple 118**: x₁ = 2 and x₂ = −1. It went soft in store, so its label is y = 0.
- **The network**: two ReLU neurons, h₁ = 1 and h₂ = 2, then σ. h₁ is the neuron of [Neural networks](wiki:neural-networks).
- **Its answer**: ŷ = 0.5, and a log loss of 0.693.

> **More detail.**
>
> - The starting weights are made up. Training starts from random ones.
> - The log loss is −log ŷ for a yes and −log(1 − ŷ) for a no, with the natural log, as in [logistic regression](wiki:logistic-regression#log-loss).
> - Training works on a **batch** of examples at once, and takes the mean of their gradients.

## Going back

![Back from the loss: 0.5 at the output, 0.5 and 1 for its weights, 0.5 and −0.5 at the neurons; one step lowers the loss to 0.337](visuals/backprop-backward.json)

The **backward pass** goes from the loss to the inputs. At each step it takes the slope that came in and multiplies it by the step's own slope, so one pass gives the gradient of every weight.

- **At the output**: σ with the log loss gives ŷ − y = 0.5 for the sum z.
- **A weight**: what came in, times the number it multiplied. For the weight from h₂, 0.5 × 2 = 1.
- **Back through a neuron**: times its weight, then times ReLU's slope, 1 here.
- **One step**: with η = 0.1, the loss on apple 118 falls from 0.693 to 0.337.

> **More detail.**
>
> - The source of the picture checks all nine gradients: nudging a weight by a millionth up and down moves the loss by its gradient times the nudge.
> - Below 0, ReLU's slope is 0: nothing gets back through that neuron, and its weights get no gradient from that example.
> - For a network of dense layers, a backward pass takes up to about twice the arithmetic of a forward pass.

## The chain rule

![The slope for w₁₁, step by step: 0.5 for the loss, times 1 for z, 1 for ReLU and 2 for the input: 1, and a nudge of w₁₁ gives 1.0000](visuals/backprop-chain.json)

Each step's slope says how much its output moves when its input moves. Steps in a row multiply: the **chain rule**. So the loss's slope for w₁₁ is the product of the four slopes on its way back.

$$
\frac{∂L}{∂w_{11}} = \frac{∂L}{∂z} \cdot \frac{∂z}{∂h_1} \cdot \frac{∂h_1}{∂a_1} \cdot \frac{∂a_1}{∂w_{11}}
$$

Here ∂L/∂w is the slope of the loss L for w: how much L moves for a small move of w. z is the output's sum, h₁ the hidden neuron's output, a₁ its sum before ReLU (z in Neural networks), and w₁₁ its weight for x₁.

- **In words**: how much the loss moves for w₁₁ is how much it moves for z, times how much z moves for h₁, and so on back.
- **The numbers**: 0.5 × 1 × 1 × 2 = 1.
- **The check**: nudge w₁₁ by 0.001 up and down, and the loss moves by 1.0000 times the nudge.

> **More detail.**
>
> - Going back makes it cheap: the product from L back to h₁ is shared by every weight into h₁, so it is worked out once.
> - Libraries do this by themselves, by **automatic differentiation**: they record the steps of the forward pass and walk them back.

## A weight used twice

![One weight w = 0.5 is used on two readings, 2 °C and 4 °C: its uses get −4 and −8, and its gradient is their sum, −12](visuals/backprop-twice.json)

When one number is used in two places, each use sends its own gradient back, and they add up. A weight shared by two places gets the sum, and so does an input that feeds two neurons.

- **Two uses**: w = 0.5 on cold room 3's last two readings, 2 °C and 4 °C, to predict the next, 4 °C.
- **Each use**: the slope for ŷ, −2, times its reading: −4 and −8.
- **The sum**: −12. Raise w by 0.001 and the squared error falls by 0.012.

> **More detail.**
>
> - [Convolutional](wiki:convolutional-networks#the-same-weights-everywhere) and [recurrent](wiki:recurrent-networks) networks, later lessons, use the same weights at every place of a photo or every step in time, so their gradients are sums like this.
> - Apple 118's x₁ feeds both h₁ and h₂, so its gradient is 0.5 × 0.5 + (−0.5) × 1 = −0.25.

## What training keeps

![For 1,000 apples, training keeps 467 weights, 467 gradients and 43,000 activations; predicting keeps the weights and 32,000](visuals/backprop-memory.json)

Going back needs the numbers of the forward pass, so training keeps every layer's values, the **activations**, for each example of the batch. Predicting needs none of them once the next layer is worked out.

- **Weights**: 467 in the grading network, kept either way.
- **Gradients**: one for each weight, in training only.
- **Activations**: 43 numbers an apple, inputs included, so 43,000 for a batch of 1,000. Predicting keeps two layers at once: 32,000.
- **With depth**: with 20 hidden layers of 16, training keeps 331,000; predicting still 32,000.

> **More detail.**
>
> - So training memory grows with the batch and with the number of layers. A smaller batch saves it, and so does working some activations out again on the way back.
> - Some optimizers keep two more numbers for each weight, as [a later lesson](wiki:optimizers#adam-a-step-for-each-weight) shows.

## One training step in code

![Five lines of PyTorch: the prediction, the loss, backward for every gradient, a step of the optimizer, and the gradients cleared](visuals/backprop-code.json)

A training step does all of the above for one batch. In PyTorch it is five lines, and a loop repeats them over the batches of the training data.

$$
w ← w - η \frac{∂L}{∂w}
$$

Here w is any weight, η the learning rate (0.1 above), and ∂L/∂w its gradient for the batch: the step of [gradient descent](wiki:gradient-descent#the-slope-of-the-loss).

- **Forward**: the model's ŷ for the batch, then the loss.
- **`loss.backward()`**: the backward pass, a gradient for every weight.
- **`opt.step()`**: one step down; plain gradient descent moves each weight as above.
- **`opt.zero_grad()`**: PyTorch adds new gradients to the old ones, so they are cleared before the next batch.

> **More detail.**
>
> - One pass over all the training data is an **[epoch](wiki:gradient-descent#epoch-batch-and-step)**.
