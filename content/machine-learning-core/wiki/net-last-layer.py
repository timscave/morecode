"""The last layer and the loss of a network, for each kind of answer Pomwick asks for."""

from visuals import column, records, still

ROWS = [
    ["weeks kept", "1, none", "MSE"],
    ["bruised?", "1, sigmoid", "log loss"],
    ["grade", "3, softmax", "log loss"],
]
still(
    "A number: one neuron as it is. A yes or no: one, through σ. One of 3 grades: three, softmax.",
    column(records(["answer", "last layer", "loss"], ROWS, focus="last layer"), title="One network, three kinds of answer"),
)
