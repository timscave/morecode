"""Which tokens each token's attention can see in the three kinds of transformer: an encoder sees
the whole text, a decoder the tokens up to it, and the decoder of an encoder-decoder also looks at
every token of the text the encoder read (cross-attention). A ✓ is a token seen, a hidden cell one
the mask hides."""

from visuals import column, grid, matrix, still

QUESTION = ["is", "my", "basil", "dead"]  # a gardener's question, 4 tokens
GERMAN = ["ist", "mein", "Kohl", "tot"]  # a German question, read by the encoder
ENGLISH = ["is", "my", "cabbage", "dead"]  # its English, written by the decoder
N = 4

SEEN = [[1] * N for _ in range(N)]
FULL = [[True] * N for _ in range(N)]
CAUSAL = [[j <= i for j in range(N)] for i in range(N)]
assert sum(map(sum, FULL)) == 16 and sum(map(sum, CAUSAL)) == 10  # 4 × 4, and 4 + 3 + 2 + 1


def sees(rows, cols, mask, title):
    return matrix(grid(SEEN, title, rows=rows, cols=cols, scale=(0, 1), numbers=lambda v: "✓", hide=lambda i, j: not mask[i][j]))


still(
    "An encoder lets each token see all 4; a decoder only those up to it; an encoder-decoder's decoder also sees every token the encoder read.",
    column(sees(QUESTION, QUESTION, FULL, "sees all"), title="Encoder", note="sort or search a question"),
    column(sees(QUESTION, QUESTION, CAUSAL, "sees earlier"), title="Decoder", note="write an answer"),
    column(sees(ENGLISH, GERMAN, FULL, "reads the German"), title="Encoder-decoder", note="turn a text into another"),
)
