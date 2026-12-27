"""What to page someone for and what to only draw. A page needs a person who can act within hours, and
every extra signal pages on quiet days too: 30 features checked each day show it in numbers."""

from visuals import column, records, still

FEATURES = 30  # assumed: the features of the rental check and the models beside it
quiet_1_in_100 = 1 - 0.99**FEATURES  # each feature's level is passed by 99 quiet days in 100
quiet_1_in_1000 = 1 - 0.999**FEATURES
assert round(100 * quiet_1_in_100) == 26 and round(100 * quiet_1_in_1000) == 3

REQUESTS, FALLBACKS_NOW, PAGE_AT = 10_400, 104, 312  # a day's requests, usual fallbacks (1 in 100), and 3 in 100
assert FALLBACKS_NOW == REQUESTS // 100 and PAGE_AT == 3 * FALLBACKS_NOW == round(0.03 * REQUESTS)

page = [
    ["near 50 ms", "model, features"],
    ["312 fallbacks", "model's time"],
    ["value absurd", "its owner"],
    ["declined off 1", "units, features"],
    ["caught low", "claims, retrain"],
]
draw = [
    ["PSI over level", "which feature"],
    ["chance given", "label rate?"],
    ["a new city", "new inputs"],
    ["spring's mix", "season"],
    ["spread moves", "unit, range"],
]
assert all(len(a) + 1 + len(b) <= 32 for a, b in page + draw)

still(
    f"30 features a day: {quiet_1_in_100:.0%} of quiet days page at 1 in 100, {quiet_1_in_1000:.0%} at 1 in 1,000 (assumed).",
    column(records(["page someone", "look at"], page, focus="page someone", now=[2, 3]), title="Someone can act today"),
    column(records(["only draw", "look for"], draw), title="Look at it each week"),
)
