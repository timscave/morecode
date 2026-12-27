"""What three ways of tuning from rewards need, as the papers describe them: RLHF as in InstructGPT
(Ouyang et al., 2022: ranked answers, a reward model, PPO with sampling from the model, a penalty
for moving from the supervised model), DPO (Rafailov et al., 2023: preference pairs and a frozen
reference, no reward model and no sampling during training) and a checkable reward as in the
verifiable-rewards stage of Tulu 3 (Lambert et al., 2024: a program says right or wrong, PPO with
sampling, a penalty for moving from the reference)."""

from visuals import column, records, still

ROWS = [
    ["ranked pairs", "yes", "yes", "no"],
    ["reward model", "yes", "no", "no"],
    ["check program", "no", "no", "yes"],
    ["sampling", "yes", "no", "yes"],
    ["a reference", "yes", "yes", "yes"],
]
assert all(len(r[0]) + 4 + 3 + 5 + 6 <= 32 for r in ROWS)

still(
    "What each method needs, as the papers describe it. Of these three, only RLHF trains a reward model, and only DPO needs no sampling.",
    column(
        records(["needs", "RLHF", "DPO", "check"], ROWS, focus="needs"),
        title="Three ways to tune from rewards",
    ),
)
