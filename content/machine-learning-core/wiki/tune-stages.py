"""The same question to a base model, then after instruction tuning, then after preference tuning.
Every text is made up for the lesson: no model wrote it. A base model continues text; one tuned on
instructions answers, in the voice of its examples; one tuned on preferences leans to the answers
people picked, here the voice Leafline wants: the likely cause first, then one thing to do today."""

from visuals import records, step

BASE = [
    "Why are my tomatoes",
    "splitting? Why are my",
    "beans not climbing?",
    "How do I stop slugs",
    "eating my lettuce?",
    "",
    "",
]
INSTRUCTED = [
    "Courgettes can wilt for",
    "many reasons. Check the",
    "water, the light, pests",
    "and the soil. You could",
    "also feed the plant.",
    "",
    "",
]
PREFERRED = [
    "Most likely too little",
    "water in the heat: the",
    "leaves wilt at noon and",
    "recover by evening.",
    "Today: water deeply at",
    "the base, early, and",
    "not on the leaves.",
]
for lines in (BASE, INSTRUCTED, PREFERRED):
    assert len(lines) == 7 and all(len(line) <= 23 for line in lines)  # a table's width at 390 px with the first column


def card(stage, lines):
    return records(["tuned on", "the model writes"], [[stage if i == 0 else "", line] for i, line in enumerate(lines)], focus="the model writes")


step("A base model is given “Why are my courgettes wilting?” and continues the text: more questions, no answer.", card("nothing", BASE))
step("After tuning on instructions, questions with written answers, it answers, but in a general way.", card("answers", INSTRUCTED))
step("After tuning on preferences, it leans to what gardeners picked: the cause first, then one thing to do.", card("picks", PREFERRED))
