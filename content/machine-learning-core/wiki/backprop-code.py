"""One training step in PyTorch: forward, loss, backward, a step of the optimizer, and the slopes
cleared for the next batch."""

from visuals import column, records, still

ROWS = [
    ["ŷ = model(x)", "forward"],
    ["loss = loss_fn(ŷ, y)", "the loss"],
    ["loss.backward()", "gradients"],
    ["opt.step()", "descend"],
    ["opt.zero_grad()", "clear them"],
]
still(
    "One batch: forward, the loss, backward, a step down, and the gradients cleared for the next.",
    column(records(["line", "does"], ROWS, focus="line", now=2), title="One training step"),
)
