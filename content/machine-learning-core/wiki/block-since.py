"""What most large language models do differently from the transformer of 2017. Each line comes
from a paper named in the lesson; "many models now" is what many recent open models use, not all."""

from visuals import column, records, still

ROWS = [
    ["norm", "after add", "branch in"],
    ["kind", "LayerNorm", "RMSNorm"],
    ["ffn", "ReLU", "SwiGLU"],
    ["places", "waves", "rotary"],
    ["K, V", "each head", "shared"],
    ["model", "enc-dec", "decoder"],
    ["ffns", "one", "experts (some)"],
]
assert len(ROWS) == 7

still(
    "Since 2017: norm on each branch's input, RMSNorm, SwiGLU, rotary positions, shared keys and values, decoders alone; experts in some.",
    column(records(["part", "2017", "many models now"], ROWS, focus="many models now"), title="The transformer, then and now"),
)
