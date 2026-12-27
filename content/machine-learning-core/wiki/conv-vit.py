"""The vision transformer's own table: with 303 million pre-training images it is ahead of a ResNet
of the same pre-training; with 14 million it has 85.30%, and the table has no ResNet at that size. Pomwick's photos cut into patches, counted."""

from visuals import column, records, still

# ImageNet top-1 accuracy, in %, after fine-tuning on ImageNet: Table 2 of the paper.
ROWS = [
    ["ViT-L/16", "303M", 87.76],
    ["BiT-L ResNet152x4", "303M", 87.54],
    ["ViT-L/16", "14M", 85.30],
]
assert ROWS[0][2] > ROWS[1][2] > ROWS[2][2]

# Pomwick's 64 × 64 × 3 photo in patches of 16 × 16 pixels.
side, patch = 64, 16
patches = (side // patch) ** 2
numbers = patch * patch * 3
assert (patches, numbers) == (16, 768)

still(
    "Pre-trained on the same 303 million images, the vision transformer is 0.22 points ahead of BiT-L, a ResNet152x4. On 14 million, it gets 85.30%.",
    column(
        records(["model", "images", "top-1"], [[m, d, f"{a:.2f}%"] for m, d, a in ROWS], focus="top-1", now=0),
        title="Pre-trained on, then fine-tuned",
        note="top-1 accuracy on ImageNet, in the paper's Table 2",
    ),
)
