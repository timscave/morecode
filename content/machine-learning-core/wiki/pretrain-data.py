"""From raw pages to training text. First column: 8 web pages, made up for Leafline, and what a
pipeline does to each: filter, remove copies, keep test text out. Second column: how often the
training of GPT-3 saw each of its sources, as the paper "Language Models are Few-Shot Learners"
(2020) prints in its Table 2.2 ("Epochs elapsed when training for 300B tokens"): sources are not
drawn in proportion to their size."""

from visuals import bars, column, records, still

# 8 pages: the verdict and, for the pages that stay, nothing more is done to them.
PAGES = [
    ("basil frost tips", "keep"),
    ("buy seeds now!!!", "spam"),
    ("basil frost tips", "copy of 1"),
    ("basil, frost tips.", "near copy of 1"),
    ("slug traps, tested", "keep"),
    ("ok", "too short"),
    ("test: why is my…", "test question"),
    ("courgette watering", "keep"),
]
KEPT = [i for i, (_, verdict) in enumerate(PAGES) if verdict == "keep"]
DROPPED = [i for i in range(len(PAGES)) if i not in KEPT]
assert len(PAGES) == 8 and KEPT == [0, 4, 7] and len(DROPPED) == 5
assert all(len(page) + len(verdict) + 4 <= 36 for page, verdict in PAGES)  # the table's width at 390 px

# Table 2.2 of the GPT-3 paper, as printed: tokens in billions, and times seen in 300 billion tokens.
GPT3 = [("Common Crawl", 410, 0.44), ("WebText2", 19, 2.9), ("Books1", 12, 1.9), ("Books2", 55, 0.43), ("Wikipedia", 3, 3.4)]
assert sum(tokens for _, tokens, _ in GPT3) == 499
# The largest source is seen less than once, and the smallest more than 3 times.
assert max(GPT3, key=lambda row: row[1])[2] < 1 and min(GPT3, key=lambda row: row[1])[2] > 3

still(
    "First: 8 made-up pages, 5 dropped and 3 kept. Second: GPT-3 saw its largest source, Common Crawl, 0.44 times and its smallest, Wikipedia, 3.4 times.",
    column(
        records(
            ["page", "verdict"],
            [[page, verdict] for page, verdict in PAGES],
            focus="verdict",
            bad=DROPPED,
        ),
        title="What the pipeline does to 8 pages",
        note="made up, for Leafline",
    ),
    column(
        bars(*[(name, epochs, f"{epochs}×") for name, _, epochs in GPT3]),
        title="How often each source was seen",
        note="GPT-3, in training; 410, 19, 12, 55 and 3 billion tokens",
    ),
)
