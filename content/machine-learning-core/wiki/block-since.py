"""What most large language models do differently from the transformer of 2017. Each line comes
from a paper named in the lesson; "now" is what many recent open models use, not all."""

from visuals import column, records, still

ROWS = [
    ["norm at", "after add", "branch in"],
    ["norm", "LayerNorm", "RMSNorm"],
    ["ffn", "ReLU", "SwiGLU"],
    ["places", "waves", "rotary"],
    ["K, V", "each head", "shared"],
    ["model", "enc-dec", "decoder"],
    ["ffn kind", "one", "experts"],
]
assert len(ROWS) == 7

still(
    "Since 2017: the norm moved to each branch's input, RMSNorm, SwiGLU, rotary positions, shared keys and values, decoders alone, and experts in some models.",
    column(records(["part", "2017", "now"], ROWS, focus="now"), title="The transformer, then and now"),
)
