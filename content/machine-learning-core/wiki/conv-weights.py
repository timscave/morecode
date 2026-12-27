"""A convolution is a dense layer whose weights are the same filter at every place, and 0 elsewhere:
the same 3 × 3 photo with a dense layer and with a 2 × 2 filter, and Pomwick's 64 × 64 × 3 photo."""

from visuals import bars, column, grid, matrix, still

# A 3 × 3 photo, 9 numbers in, a 2 × 2 filter: 4 numbers out.
SIDE, K = 3, 2
FILTER = [[1, 2], [3, 4]]  # four weights, to tell them apart
OUT = SIDE - K + 1

# The dense layer that does the same: one row of 9 weights for each of the 4 outputs, 0 where the
# filter does not reach.
dense = []
for i in range(OUT):
    for j in range(OUT):
        row = [0] * (SIDE * SIDE)
        for a in range(K):
            for b in range(K):
                row[(i + a) * SIDE + (j + b)] = FILTER[a][b]
        dense.append(row)
assert len(dense) * len(dense[0]) == 36
assert sum(w != 0 for row in dense for w in row) == 16  # 4 outputs × 4 weights each
assert sorted({w for row in dense for w in row}) == [0, 1, 2, 3, 4]  # but only four different numbers
# And it gives the same numbers as sliding the filter.
photo = [[5, 0, 2], [1, 7, 3], [4, 6, 8]]
flat = [v for row in photo for v in row]
slid = [sum(photo[i + a][j + b] * FILTER[a][b] for a in range(K) for b in range(K)) for i in range(OUT) for j in range(OUT)]
assert [sum(w * v for w, v in zip(row, flat)) for row in dense] == slid

# Pomwick's photo: 64 × 64 pixels in 3 colours, and 16 neurons or 16 filters.
PIXELS = 64 * 64 * 3
NEURONS = 16
dense_weights = PIXELS * NEURONS
dense_all = dense_weights + NEURONS  # with a bias for each neuron
conv_weights = NEURONS * 3 * 3 * 3  # each filter looks at 3 × 3 pixels of all 3 colours
conv_all = conv_weights + NEURONS
assert (PIXELS, dense_weights, dense_all) == (12_288, 196_608, 196_624)
assert (conv_weights, conv_all) == (432, 448)
# With padding of 1 and a step of 1 each filter writes a 64 × 64 map: 16 maps.
outputs = 64 * 64 * NEURONS
assert outputs == 65_536
assert 64 * 64 * 27 * NEURONS == 1_769_472  # multiplications of the convolution
assert dense_weights == 196_608  # and of the dense layer: one for each weight
# A dense layer with the same 65,536 outputs:
same_outputs = PIXELS * outputs  # weights of a dense layer with the same outputs, and its multiplications
assert same_outputs == 805_306_368
assert same_outputs > 64 * 64 * 27 * NEURONS  # for the same outputs the convolution also does fewer multiplications

still(
    "On the same photo, 16 filters have 432 weights, 16 dense neurons 196,608, and a dense layer with the same 65,536 outputs 805,306,368.",
    column(
        matrix(
            grid(FILTER, "filter", scale=(0, 4)),
            grid(dense, "dense layer", rows=[f"out {n}" for n in range(1, 5)], cols=[str(n) for n in range(1, 10)], scale=(0, 4)),
            signs="→",
        ),
        title="A 3 × 3 photo, a 2 × 2 filter",
        note="the same 4 weights in 4 places, and 0 elsewhere",
    ),
    column(
        bars(
            ("dense, 16 neurons", dense_weights, "196,608"),
            ("conv, 16 filters", conv_weights, "432", None, "now"),
        ),
        title="Pomwick's 64 × 64 × 3 photo",
        note="weights, not counting biases",
    ),
)
