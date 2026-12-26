"""Bad rentals are known only when owners claim, up to 4 weeks after the return: the last weeks
look clean, and a model trained on them learns that they were."""

from visuals import box, line, plot, point, step

WEEKS = list(range(1, 13))  # the week each tool came back; today is the end of week 13
BAD_A_WEEK = 70  # assumed: 70,000 rentals a week, 1 in 1,000 bad
CLAIMED_BY = [0.4, 0.7, 0.9, 1.0]  # assumed: the share of a week's bad rentals claimed 1, 2, 3 and 4 weeks on


def known(week, today):
    """The bad rentals of a week of returns that have been claimed by the end of week `today`."""
    waited = today - week  # whole weeks since the last return of that week
    return round(BAD_A_WEEK * CLAIMED_BY[min(waited, 4) - 1]) if waited >= 1 else None


today = [known(w, 13) for w in WEEKS]
assert today[-4:] == [70, 63, 49, 28]
missing = sum(BAD_A_WEEK - k for k in today)
assert missing == 7 + 21 + 42 and missing == 70  # a whole week of bad rentals, counted as good
in_four = [known(w, 16) for w in WEEKS]
assert all(k == BAD_A_WEEK for k in in_four)


def picture(counts, labels=(), wait=False, mark_last=False):
    points = [point(w, k, label=f"{k}" if i in labels else None, mark="now" if mark_last and i >= 9 else None) for i, (w, k) in enumerate(zip(WEEKS, counts))]
    areas = [box(left=9.5, group=None)] if wait else []
    return plot(
        ("week of return", 0, 13),
        ("bad rentals known", 0, 80),
        points=points,
        lines=[line([(w, k) for w, k in zip(WEEKS, counts)], mark="now"), line([(1, BAD_A_WEEK), (12, BAD_A_WEEK)], dashed=True)],
        areas=areas,
    )


step(
    "Each week 70 of 70,000 rentals go bad. At the end of week 13, only **28** of week 12's are known.",
    picture(today, labels=(11,)),
)
step(
    "Owners claim up to 4 weeks after a return: 4 in 10 in the first week, all by the fourth.",
    picture(today, labels=(9, 10, 11), mark_last=True),
)
step(
    "Trained today, a model counts 7 + 21 + 42 = **70** bad rentals as good: the last weeks look clean.",
    picture(today, labels=(9, 10, 11), mark_last=True),
)
step(
    "3 weeks later the same weeks are full: 70 each. The claims were late, not missing.",
    picture(in_four, labels=(11,)),
)
step(
    "So train only on weeks whose claims are all in: 1 to 9 today. Later weeks wait.",
    picture(today, labels=(11,), wait=True),
)
