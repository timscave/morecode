+++
title = "Neural networks"
topics = ["Deep learning"]
order = 1
+++

![One neuron gets apple 118's two numbers, multiplies each by its weight, adds the bias, and ReLU gives 1; for apple 205 it gives 0](visuals/net-neuron.json)

A **neural network** is simple units, the **neurons**, in layers. Each multiplies its inputs by weights, adds a bias, and passes the sum through an **activation**. [Pomwick](wiki:deep-learning#the-company-in-these-lessons), our example packhouse, grades apples with them.

$$
h = \text{ReLU}(w_1 x_1 + w_2 x_2 + b)
$$

Here x₁ and x₂ are the inputs, w₁ and w₂ their weights, b the bias, and h what the neuron passes on: ReLU keeps a sum above 0, and turns one below 0 into 0.

> **More detail.**
>
> - Apple 118's numbers are how far it is from the buyer's target: 15 °Brix of sugar against 13, and 6 kg of firmness against 7.
> - One neuron with σ as its activation is [logistic regression](wiki:logistic-regression): it draws one straight boundary.
> - The weights and biases are the network's **parameters**. Training finds them, as [Backpropagation](wiki:backpropagation) shows.

## What a hidden layer adds

![40 apples by sugar and firmness: a straight line leaves 13 on the wrong side, and a trained network with three hidden neurons none](visuals/net-rings.json)

A layer between the inputs and the output is a **hidden layer**. Each of its ReLU neurons grows past a straight line of its own, and the output weighs them, so the boundary can bend and close around a group.

- **One straight line**: logistic regression leaves 13 of these 40 apples on the wrong side, on the training data.
- **Three hidden neurons**: 0 of the 40 training apples wrong, from 5 of 10 random starts.
- **Each hidden neuron** is 0 on one side of its line, and grows on the other.
- **Wide enough**: one hidden layer with enough neurons can come as close as you like to any continuous function on a closed, bounded range.

> **More detail.**
>
> - That last fact, the **universal approximation theorem**, says nothing about how many neurons it takes, nor whether training finds the weights. For some functions, more layers need far fewer neurons than one wide layer.
> - Training here is 4,000 steps of [gradient descent](wiki:gradient-descent). From the 5 other starts it stops with 2 to 13 apples wrong.
> - The 40 apples are made up: the 20 that kept well are near the target, the 20 others farther off on every side.

## Why an activation

![Two layers without an activation work out to the straight line ŷ = x − 1; with ReLU, the same weights give a line that bends](visuals/net-no-activation.json)

Without an activation, a layer only multiplies and adds, and so does the next: together they are one straight line again. The activation is what lets a second layer add something.

- **No activation**: h₁ = 2x − 2 and h₂ = −x − 1, added up with a bias of 2, make ŷ = x − 1.
- **The same as one layer**, with w = 1 and b = −1, however many layers are stacked.
- **With ReLU**: the same weights give ŷ = 2 from x = −1 to 1, rising on both sides.

> **More detail.**
>
> - In general, layer 2's weights times layer 1's are one set of weights, and the biases fold in the same way.
> - Here x is how far an apple's sugar is from the target, in °Brix.

## Activation functions

![The sigmoid σ from 0 to 1, tanh from −1 to 1, ReLU at 0 below 0 and z above, and GELU, a smooth ReLU](visuals/net-activations.json)

An activation bends a neuron's sum z. ReLU and GELU are common in hidden layers today. σ and tanh squash the sum between two values, which suits a chance, or a gate in a [recurrent network](wiki:recurrent-networks#the-gates-of-an-lstm).

- **σ, the sigmoid**: from 0 to 1, and 0.5 at z = 0, as in logistic regression.
- **tanh**: from −1 to 1, and 0 at z = 0.
- **ReLU**: z itself above 0, and 0 below. Cheap, and its slope is 1 wherever it is above 0.
- **GELU**: like ReLU but smooth, dipping to −0.17 near z = −0.75. BERT and GPT-2 use it.

> **More detail.**
>
> - Far from 0, σ and tanh are nearly flat: their slope is near 0, so little gets back to the weights in training.
> - A ReLU neuron whose sum is below 0 for every example has slope 0 there, and stops learning. Leaky ReLU keeps a small slope below 0.
> - GELU(z) is z times the chance that a number from a standard normal distribution is below z.

## Counting the parameters

![Pomwick's grading network, from 8 measures through 16 and 16 neurons to 3 grades: 144, 272 and 51 parameters, 467 in all](visuals/net-count.json)

A layer that joins every input to every neuron, a **dense layer**, has a weight for each pair and a bias for each neuron. Pomwick's grading network, from 8 measures of an apple to its 3 grades, has 467.

- **8 → 16**: 8 × 16 = 128 weights and 16 biases, 144.
- **16 → 16**: 256 weights and 16 biases, 272.
- **16 → 3**: 48 weights and 3 biases, 51: one output for each grade.

> **More detail.**
>
> - The 8 measures are weight, width, height, red share, spots, bruised area, sugar and firmness.
> - A photo of 64 × 64 pixels in 3 colours is 12,288 numbers. A dense layer of 256 neurons on it has 3,145,728 weights, which is one reason photos get [convolutional networks](wiki:convolutional-networks).
> - In scikit-learn 1.10, `MLPClassifier` is such a network, with one hidden layer of 100 ReLU neurons by default.

## The last layer and the loss

![A number: one neuron with no activation and the MSE. A yes or no: one, through σ, and the log loss. One of three grades: three, softmax](visuals/net-last-layer.json)

The hidden layers can be the same whatever the question. The last layer and the loss fit the kind of answer: a number, a yes or no, or one class out of several.

- **A number**, such as the weeks an apple keeps: one neuron with no activation, and the mean squared error of [linear regression](wiki:linear-regression).
- **A yes or no**, such as whether it is bruised: one neuron through σ, and the [log loss](wiki:logistic-regression#log-loss).
- **One of three grades**: three neurons through softmax, and the [log loss of the true grade](wiki:logistic-regression#more-than-two-classes).

> **More detail.**
>
> - The log loss is −log of the chance given to what really happened. Softmax turns the three sums into chances that add up to 1.
> - Several yeses at once, such as the defects of one apple, take one neuron through σ for each, each with its own log loss.
