+++
title = "Sequences and recurrent networks"
topics = ["Deep learning"]
order = 7
+++

![Four readings of cold room 3 go in one at a time, each with the last state: the state goes 0.45, 0.90, 0.99, 0.92, with the same weights at each step](visuals/rnn-state.json)

A **recurrent network** reads a sequence one step at a time and carries a **state** from step to step. [Pomwick](wiki:deep-learning#the-company-in-these-lessons)'s cold rooms are sequences: each reads its temperature every 10 minutes, 144 times a day.

$$
h_t = \tanh(w_x x_t + w_h h_{t-1})
$$

Here x is the reading at step t, h the state after it, and w_x and w_h two weights, the same at every step (1.2 and 0.9, made up). tanh keeps h between −1 and 1, and the bias is left out.

- **The readings** are °C above the 1 °C the room is kept at: 0.4, 0.9, 1.5 and 0.6.
- **The state** after the last, 0.92, still holds the big reading before it: the last alone would give 0.62.
- **Any length**: the same network reads 4 readings or 4,000; text is read word by word the same way.
- **Training** goes back through the steps, and the shared weights get gradients that add up, as in [a weight used twice](wiki:backpropagation#a-weight-used-twice).

> **More detail.**
>
> - The last state goes through a layer like any other: one neuron with no activation for the next reading.
> - Going back through the steps of one sequence is backpropagation on the network unrolled in time.

## Memory that fades

![After 1 reading a change of 1 in the first reading changes the state by 0.54; after 5, 0.062; after 10, 0.0013; after 30, about 10⁻¹⁰ with these readings](visuals/rnn-fade.json)

Each step multiplies the first reading's effect by the weight w_h and by tanh's slope, 1 − h², at most 1. With w_h = 0.9 each factor is below 1 and the product shrinks: the state forgets, and the gradient for the early steps shrinks too, the **vanishing gradient**.

- **After 1 reading**: a change of 1 in x₁ changes the state by 0.54. After 5: 0.062. After 10: 0.0013.
- **After 30 readings**, 5 hours: 0.00000000013, about 10⁻¹⁰ with these readings. Most of the fall is tanh's slope: 0.9²⁹ alone is 0.047.
- **Worked out** in the source, step by step, and checked by nudging x₁ a millionth. The state hardly knows the door opened.
- **The other way**: if weight times slope is above 1, the product grows and the gradient explodes. [Clipping it](wiki:training-deep-networks#clipping-a-gradient) is the usual remedy.

> **More detail.**
>
> - The same product is the size of the gradient that gets back from step 30 to step 1.
> - The first reading is 0.8 °C above the set point, and the 29 after it are made-up quiet ones, from 0 to 0.4. With 0s after the first the figure is 0.0059, not 10⁻¹⁰: the number belongs to these readings.

## The gates of an LSTM

![An LSTM's forget gate keeps 0.90 of memory 2.0, its write gate lets in 0.20 of the new 0.50, giving 1.90, and its read gate shows 0.80 of it; the gates are made up](visuals/rnn-lstm.json)

An **LSTM** keeps a memory c beside its state, and three **gates**: numbers from 0 to 1, worked out from the reading and the last output, that scale things. The forget gate scales the old memory, the write gate the new content, and the read gate what it shows.

$$
c_t = f_t \cdot c_{t-1} + i_t \cdot g_t
$$

Here f is the forget gate, i the write gate and g the new content, a number from −1 to 1. The state is h = o · tanh(c), with o the read gate. The gates in the picture are made up.

- **One step**: forget 0.90 keeps 1.80 of the memory 2.0, write 0.20 lets in 0.10 of 0.50, so the memory is 1.90.
- **The state** is h = 0.80 × tanh(1.90) = 0.77, with the read gate at 0.80.
- **Eased, not ended**: back through the memory, each step multiplies by f. With f = 0.99 at every step, 0.75 is left after 29; with 0.9, 0.047.
- **The other paths** go through the output with weights and slopes, so a gradient can still fade or explode.

> **More detail.**
>
> - The sums behind the gates are made up. In a network, each is its own weights times the reading and the last output, plus a bias, through σ.
> - A GRU is a lighter design with two gates and no separate memory.

## A week in, tomorrow out

![Three forecasts from a small recurrent network, each reading seven days of cold room 3's highest reading and saying the next: Monday day 120, Thursday day 123, Saturday day 125](visuals/rnn-forecast.json)

To forecast, cut the past into windows: seven days of highest readings in, the next day's as the label. The network reads the seven in turn, and its last state gives the forecast. Fit on early days and score on later ones, never the other way round.

- **The series is made up**: cold room 3, a reading every 10 minutes for 140 days, hotter on weekdays when its door opens.
- **No later day chose anything**: the size and the steps were chosen on days 99 to 119, the network fitted again on days 1 to 119 (112 windows) and scored once on days 120 to 140.
- **Not shuffled**: [a random split](wiki:data-splits-and-leakage#a-random-split-lets-the-future-in) would put days after the test day into training.
- **Three forecasts**: 1.82 °C for a Monday that was 1.63, 1.83 for a Thursday that was 2.12, 1.36 for a Saturday that was 1.36.

> **More detail.**
>
> - The network has 4 units and 100 steps of gradient descent with η = 0.5. Of 3 sizes (2, 3, 4) and 3 step counts (100, 200, 400), with 5 starts each, fitted on the windows up to day 98, these had the lowest median error on days 99 to 119: 0.158 °C. η was not tuned.
> - Day 1 is a Monday. The doors open from 6 to 18 o'clock on weekdays, and a compressor swings the temperature by 0.3 °C.

## First, a baseline

![Mean error on the 21 later days: the average 0.27, yesterday's 0.26, last week's 0.21, the mean of the last four weeks 0.19, the network, median of 40 starts, 0.21](visuals/rnn-baseline.json)

Before a network, try numbers you already have: the average, yesterday's reading, last week's, the mean of the last four weeks. A model has to beat them on later days to earn its place.

- **Last week's, 0.21 °C**, beats yesterday's, 0.26, on these 21 days: on the three later Saturdays yesterday's missed by 0.54 and last week's by 0.03.
- **The mean of four weeks**, 0.19, does better still on these 21 days, with no model at all.
- **The network**: over 40 starts the median is 0.21 and the range 0.18 to 0.26, so no better than last week's. Only 2 starts beat 0.19.
- **All on the 21 later days**, as mean error of tomorrow's highest reading. 21 days are few: a different 21 could order them differently.

> **More detail.**
>
> - That does not make recurrent networks poor forecasters. This one is small, with 112 windows and a made-up series where much of the day-to-day change is chance.
> - Mean error is the average of the gaps, ignoring their sign, in °C.

## Which one when

![On a week of readings every 10 minutes: lags in a tree work on the lags you pick, a recurrent network takes 1,008 steps in a row, a transformer looks at 1,016,064 pairs at once](visuals/rnn-choose.json)

Three families can read a series. They differ in what they are handed, how the work grows with the length, and how much data they want.

- **Lags and trees**: the last values, averages and the weekday, as columns of a table for a [boosted tree](wiki:gradient-boosting#boosted-trees-on-tables). Cheap, and a strong second baseline.
- **Recurrent**: a state carried from step to step, so a stream can be read as it arrives. 1,008 steps, one after another.
- **[Transformer](wiki:transformer-block)**: looks back at every step at once, with [attention](wiki:attention). 1,008 readings make 1,016,064 pairs, all at once, and it usually wants more data.
- **Start** with a baseline, then lags in a tree, and move on when the network beats them on later days.

> **More detail.**
>
> - A paper of May 2022, "Are Transformers Effective for Time Series Forecasting?", found a one-layer linear model ahead of the Transformer-based forecasters of its day, for long-term forecasting on nine datasets. Later designs may differ: check on your own series.
