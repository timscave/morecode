"""What 50 million vectors of 256 numbers take in memory: as 32-bit numbers, as 16-bit numbers, and compressed to 64
bytes with an 8-byte id."""

from visuals import column, records, still

IMAGES, D = 50_000_000, 256


def gb(nbytes):
    return f"{nbytes * IMAGES / 1e9:.1f} GB"


FULL, HALF, CODE, ID = 4 * D, 2 * D, 64, 8
assert (FULL, HALF) == (1_024, 512)
assert (gb(FULL), gb(HALF), gb(CODE + ID)) == ("51.2 GB", "25.6 GB", "3.6 GB")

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
