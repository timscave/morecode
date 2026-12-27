"""What goes wrong in tuning, each from a paper. Forgets: InstructGPT (Ouyang et al., 2022) measured
drops on public tasks after RLHF (SQuAD, DROP, HellaSwag, WMT15 French to English) and reduced them
by mixing in pretraining text (PPO-ptx); "LoRA Learns Less and Forgets Less" (Biderman et al., 2024)
compared LoRA with full fine-tuning on code and maths for Llama-2-7B. Flatters: Sharma et al. (2023,
Towards Understanding Sycophancy in Language Models) found that five assistants apologised, after
"Are you sure?", for a correct answer on 42% to 98% of questions. Learns the grader: Gao et al.
(2022) measured a stand-in reward model's score going up with distance from the starting model while
a larger "gold" reward model's score went up and then down. The curve here is assumed, with the form
Gao et al. fitted for best-of-n sampling, R = d (a - b d) for the gold score; the stand-in's score is
drawn as a straight line, as they found it grow."""

from visuals import bars, column, line, plot, records, still

ROWS = [
    ["forgets", "old tasks get worse"],
    ["flatters", "drops right answers"],
    ["games grader", "true score falls"],
]
assert all(len(a) + len(b) <= 36 for a, b in ROWS), [len(a) + len(b) for a, b in ROWS]

A_, B_ = 1.0, 0.2  # assumed, for the gold curve
gold = lambda d: d * (A_ - B_ * d)
proxy = lambda d: 0.9 * d
TOP = A_ / (2 * B_)
assert TOP == 2.5 and gold(TOP) == 1.25
assert gold(5) == 0.0

still(
    "First: three ways tuning goes wrong, each found by a paper. Second: an assumed picture of the last one, with the stand-in score rising while the true score peaks and falls.",
    column(records(["goes wrong", "a paper found"], ROWS, focus="goes wrong"), title="Three ways it goes wrong"),
    column(
        plot(
            ("distance from start", 0, 5),
            ("score", 0, 4.5),
            lines=[line(proxy, name="stand-in"), line(gold, name="true")],
        ),
        title="Stand-in and true score",
        note="assumed shape",
    ),
)
