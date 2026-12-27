"""One step of training Leafline's model on 4 GPUs, split three ways, with what each way copies and
sends worked out. A step has a batch of 4 sequences of 4,096 tokens. Assumed: the gradients are
sent at 16 bits, and the state of a parameter is 16 bytes (see `pretrain-memory`). The sums count
what each GPU sends in a ring all-reduce, 2 × (n − 1) ÷ n times the size of what is added up, and
leave out the table's scoring of the next token and the norms (Megatron-LM, 2019: 2 all-reduces in
the forward pass and 2 in the backward pass for each layer; ZeRO, 2019: 2Ψ elements for a data
parallel step)."""

from visuals import at, go, scene, step

PARAMETERS = 1_273_595_904
WIDTH, LAYERS, SEQUENCE, SEQUENCES, GPUS = 2_048, 24, 4_096, 4, 4
RING = 2 * (GPUS - 1) / GPUS
assert RING == 1.5

# Data: every GPU holds the whole model, and the gradients (16 bits) are added up over the ring.
gradients = PARAMETERS * 2
data_sent = RING * gradients
assert round(gradients / 1e9, 2) == 2.55 and round(data_sent / 1e9, 2) == 3.82
assert round(PARAMETERS * 16 / 1e9, 2) == 20.38

# Layers: each GPU holds 6 layers. A hand-over is one sequence's vectors, 4,096 × 2,048 numbers at 16
# bits, forward, and the same size of gradient backward.
layer = 4 * WIDTH * WIDTH + 2 * WIDTH * 4 * WIDTH + 2 * WIDTH  # attention, feed-forward, the 2 norms
assert layer == 50_335_744
middle = 6 * layer
ends = middle + 32_000 * WIDTH  # the first and the last also hold the table (tied)
assert (round(16 * middle / 1e9, 2), round(16 * ends / 1e9, 2)) == (4.83, 5.88)
handover = SEQUENCE * WIDTH * 2
assert round(handover / 1e6, 1) == 16.8
per_boundary = handover * SEQUENCES * 2  # 4 sequences, forward and backward
assert round(per_boundary / 1e6) == 134
idle = GPUS - 1  # slots a GPU waits, with the 4 sequences as micro-batches (GPipe's schedule)
bubble = idle / (SEQUENCES + GPUS - 1)
assert idle == 3 and round(bubble, 2) == 0.43

# Matrices: each GPU holds a quarter of every matrix; 4 adds of all the tokens' vectors in a layer.
whole = SEQUENCES * SEQUENCE * WIDTH * 2
adds = 4 * LAYERS
assert round(whole / 1e6, 1) == 67.1 and adds == 96
tensor_sent = RING * whole * adds
assert round(tensor_sent / 1e9, 2) == 9.66
norms = (2 * LAYERS + 1) * WIDTH
tensor_state = ((PARAMETERS - norms) / GPUS + norms) * 16
assert round(tensor_state / 1e9, 2) == 5.1
assert per_boundary < data_sent < tensor_sent

s = scene(wide=(680, 300), narrow=(340, 470))
ys = [45, 141, 237, 333]
for i in range(GPUS):
    s.part(f"g{i}", "block", at(100 + 160 * i, 100, size=(96, 70)), at(70, ys[i], size=(110, 64)), name=f"GPU {i + 1}")
s.part("sum", "block", at(340, 250, size=(500, 44)), at(285, 189, size=(80, 330)), name="added up")
for i in range(GPUS - 1):
    s.wire(f"r{i}", f"g{i}", f"g{i + 1}")
s.wire("r3", "g3", "g0", points=[(570, 62), (570, 28), (100, 28), (100, 62)], narrow={"points": [(133, 333), (190, 333), (190, 45), (133, 45)]})
for i in range(GPUS):
    s.wire(f"t{i}", f"g{i}", "sum", points=[(100 + 160 * i, 138), (100 + 160 * i, 225)], narrow={"points": [(133, ys[i]), (239, ys[i])]})

RING_WIRES, CHAIN_WIRES, SUM_WIRES = ["r0", "r1", "r2", "r3"], ["r0", "r1", "r2"], ["t0", "t1", "t2", "t3"]


def draw(values, shown, labels=None, now=(), moves=(), sum_value=None):
    hidden = [w for w in RING_WIRES + SUM_WIRES if w not in shown]
    return s.draw(
        values={f"g{i}": v for i, v in enumerate(values)} | ({"sum": sum_value} if sum_value else {}),
        hidden=hidden,
        now=list(now),
        moves=list(moves),
    )


step(
    "Split the data: each GPU holds the whole model, 20.38 GB of state, and 1 of the 4 sequences.",
    draw(["whole model"] * 4, shown=[]),
)
step(
    "Each GPU sends 3.82 GB, 1.5 times the 2.55 GB of gradients, to add them up. All wait for the slowest.",
    draw(["whole model"] * 4, shown=RING_WIRES, now=RING_WIRES, moves=[go(*RING_WIRES, tag="3.82 GB")]),
)
step(
    "Split the layers: 6 of 24 on each GPU, 4.83 GB of state; the first and last also hold the table: 5.88.",
    draw(["layers 1–6", "7–12", "13–18", "19–24"], shown=CHAIN_WIRES),
)
step(
    "A sequence moves on: 16.8 MB at each hand-over, and as much back. GPU 2 waits for GPU 1.",
    draw(["layers 1–6", "7–12", "13–18", "19–24"], shown=CHAIN_WIRES, now=CHAIN_WIRES, moves=[go(*CHAIN_WIRES, tag="16.8 MB")]),
)
step(
    "With 4 sequences, each GPU waits 3 of 7 slots: 43%. More, smaller sequences would wait less.",
    draw(["idle 3 of 7"] * 4, shown=CHAIN_WIRES),
)
step(
    "Split the matrices: each GPU holds a quarter of every matrix, 5.10 GB, and all 4 sequences go through.",
    draw(["¼ of matrices"] * 4, shown=SUM_WIRES),
)
step(
    "Each layer's results are added, 4 times a layer: 96 times of 67.1 MB. Each GPU sends 9.66 GB, and waits.",
    draw(["¼ of matrices"] * 4, shown=SUM_WIRES, now=SUM_WIRES, moves=[go(w, tag="9.66 GB") for w in SUM_WIRES], sum_value="96 × 67.1 MB"),
)
