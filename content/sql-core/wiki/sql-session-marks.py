"""Sessions: mark the starts, then add up the marks."""

from visuals import records, step

MINUTES = [0, 5, 20, 90, 100]
pauses = [None] + [b - a for a, b in zip(MINUTES, MINUTES[1:])]
marks_ = [0 if pause is not None and pause <= 30 else 1 for pause in pauses]
sessions = [sum(marks_[: n + 1]) for n in range(len(marks_))]
assert pauses == [None, 5, 15, 70, 10] and sessions == [1, 1, 1, 2, 2]


def table(paused=False, marked=False, numbered=False, **marks):
    return records(
        ["event", "pause", "starts", "session"],
        [
            [
                f"{10 + at // 60}:{at % 60:02}",
                ("NULL" if pauses[n] is None else f"{pauses[n]} min") if paused else "",
                marks_[n] if marked else "",
                sessions[n] if numbered else "",
            ]
            for n, at in enumerate(MINUTES)
        ],
        **marks,
    )


starts = [n for n, mark in enumerate(marks_) if mark]
step("Five events of one learner. When does a visit end? After more than 30 minutes with nothing.", table())
step("`lag` gives the time of the event before, and so the pause. The first has none.", table(True, focus="pause", now=range(5)))
step("A 1 where a session starts: at the first event, and after the pause of 70 minutes.", table(True, True, focus="starts", now=starts))
step("The running total of the marks goes up at each start. It is the number of the session.", table(True, True, True, focus="session", now=starts))
step("Group by it: one session of three events, and one of two.", table(True, True, True, focus="session", done=range(3), open=[3, 4]))
