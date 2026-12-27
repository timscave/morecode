"""What grows when a text is twice as long, in one layer of Leafline's model (16 heads of 128
numbers, vectors of 2,048): the attention weights grow 4 times, the keys and values twice, and the
matrices the layer learned not at all."""

from visuals import line, plot, point, step

HEADS, HEAD, WIDTH = 16, 128, 2_048  # Leafline's model, assumed
assert HEADS * HEAD == WIDTH


def weights(n):
    """One weight for each pair of tokens, in each head."""
    return HEADS * n * n / 1e6


def keys_and_values(n):
    """A key and a value of 2,048 numbers for each token."""
    return 2 * n * WIDTH / 1e6


PARAMETERS = 4 * WIDTH * WIDTH / 1e6  # the four matrices that make Q, K, V and the output


def parameters(n):
    return PARAMETERS


assert (weights(1_000), weights(2_000)) == (16, 64) and weights(2_000) == 4 * weights(1_000)
assert keys_and_values(2_000) == 2 * keys_and_values(1_000) and round(keys_and_values(1_000), 1) == 4.1
assert round(PARAMETERS, 1) == 16.8

LINES = {"weights": weights, "keys, values": keys_and_values, "parameters": parameters}


def picture(now, *at):
    """The three lines up to 2,000 tokens, with the values of one of them at some lengths. The axis
    across goes on past them, which leaves room for their names; the one up ends at 64 million."""
    return plot(
        ("tokens", 0, 3_200),
        ("millions of numbers", 0, 64),
        lines=[
            line([(n, f(n)) for n in range(0, 2_001, 50)], name=name, mark="now" if name == now else None)
            for name, f in LINES.items()
        ],
        points=[point(n, LINES[now](n), label=f"{LINES[now](n):.3g}" if n < 2_000 else None, mark="now") for n in at],
    )


step("A question with its notes, **1,000 tokens**: 16 million attention weights in one layer, one per pair and head.", picture("weights", 1_000))
step("Twice the tokens, **2,000**: 64 million weights, 4 times as many. Each token pairs with every other.", picture("weights", 1_000, 2_000))
step("The keys and values only double: 4.1 million numbers for 1,000 tokens, 8.2 million for 2,000.", picture("keys, values", 1_000, 2_000))
step("The four matrices the layer learned stay as they are: 16.8 million parameters at any length.", picture("parameters", 500))
