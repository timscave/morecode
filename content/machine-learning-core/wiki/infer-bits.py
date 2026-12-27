"""The same weights stored in 16, 8 and 4 bits: the memory of Leafline's model (1,273,595,904
parameters, the weights alone, without the scales that 8 and 4 bits need), and what bits do to a
model of about its size, OPT-1.3B, as measured in the paper "GPTQ: Accurate Post-Training
Quantization for Generative Pre-trained Transformers" (2022), Table 3: perplexity on WikiText2,
lower is better."""

from visuals import bars, column, still

PARAMETERS = 1_273_595_904


def gb(bits):
    return round(PARAMETERS * bits / 8 / 1e9, 2)


assert (gb(16), gb(8), gb(4)) == (2.55, 1.27, 0.64)
# The paper's numbers for OPT-1.3B, copied as they are printed.
FULL, ROUNDED_4, GPTQ_4, GPTQ_3 = 14.63, 48.17, 15.47, 20.97
assert round(GPTQ_4 - FULL, 2) == 0.84 and round(ROUNDED_4 / FULL, 1) == 3.3

still(
    "Leafline's weights: 2.55 GB at 16 bits, 1.27 at 8, 0.64 at 4. OPT-1.3B at 4 bits: 15.47 with GPTQ, 48.17 rounded plainly, 14.63 at 16.",
    column(
        bars(
            ("16 bits", gb(16), "2.55 GB"),
            ("8 bits", gb(8), "1.27 GB"),
            ("4 bits", gb(4), "0.64 GB", None, "now"),
        ),
        title="Memory of the weights",
        note="Leafline's model",
    ),
    column(
        bars(
            ("16 bits", FULL, "14.63"),
            ("4 bits, rounded", ROUNDED_4, "48.17", None, "bad"),
            ("4 bits, GPTQ", GPTQ_4, "15.47", None, "now"),
            ("3 bits, GPTQ", GPTQ_3, "20.97"),
        ),
        title="Perplexity, lower is better",
        note="OPT-1.3B, from the GPTQ paper",
    ),
)
