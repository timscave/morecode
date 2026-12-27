"""What 50 million vectors of 256 numbers take in memory: as 32-bit numbers, as 16-bit numbers, and compressed to 64
bytes with an 8-byte id."""

from visuals import column, records, still

IMAGES, D = 50_000_000, 256


def gb(nbytes):
    return f"{nbytes * IMAGES / 1e9:.1f} GB"


FULL, HALF, CODE, ID = 4 * D, 2 * D, 64, 8
assert (FULL, HALF) == (1_024, 512)
assert (gb(FULL), gb(HALF), gb(CODE + ID)) == ("51.2 GB", "25.6 GB", "3.6 GB")
# Exact search reads every full vector for each photo. On one CPU server at an assumed 250 GB/s of memory, 51.2 GB take
# about 0.2 s, over the index's 40 ms; on a GPU at about 2 TB/s, 25.6 GB of 16-bit vectors take about 13 ms.
CPU_GB_S, GPU_GB_S = 250, 2_000
assert round(FULL * IMAGES / 1e9 / CPU_GB_S, 1) == 0.2 and round(1_000 * HALF * IMAGES / 1e9 / GPU_GB_S) == 13
# The 200 found by the index are ranked again with their full vectors, kept as 16-bit numbers beside the codes.
assert 200 * HALF == 102_400  # bytes read to rank the 200 again

still(
    "256 numbers of 4 bytes: 51.2 GB for 50 million images. Compressed to 64 bytes and an id: 3.6 GB.",
    column(
        records(
            ["a vector as", "bytes", "50M"],
            [["32-bit numbers", f"{FULL:,}", gb(FULL)], ["16-bit numbers", HALF, gb(HALF)], ["64-byte code", f"{CODE} + {ID}", gb(CODE + ID)]],
            focus="50M",
            now=2,
        ),
        title="50 million vectors of 256",
    ),
)
