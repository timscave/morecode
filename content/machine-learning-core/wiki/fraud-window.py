"""The payments of card …7302 in the ten minutes before each one, kept by a stream job, and the number the check read,
logged with the payment so that training uses the same one."""

from visuals import at, go, scene, step

PAYMENTS = {"13:58": 13 * 60 + 58, "14:07": 14 * 60 + 7, "P-58213": 14 * 60 + 12}  # minutes since midnight


def held(now, before=True):
    """The card's payments of the ten minutes up to `now`: those before it, or with it."""
    return sum(now - 10 <= t < now if before else now - 10 < t <= now for t in PAYMENTS.values())


assert held(13 * 60 + 58, False) == 1 and held(14 * 60 + 7) == 1 and held(14 * 60 + 7, False) == 2
assert held(14 * 60 + 8, False) == 1  # 13:58 is ten minutes old at 14:08
assert held(14 * 60 + 12) == 1  # what the check reads for P-58213: the payment of 14:07

s = scene(wide=(690, 300), narrow=(340, 480))
s.part("pays", "phone", at(50, 60), at(70, 40), name="Payments")
s.part("job", "server", at(190, 60, value=(0, -48)), at(70, 150, value=(100, 0)), name="Stream job")
s.part("now", "block", at(380, 60, size=(150, 56), badge=(0, -46)), at(70, 265, size=(120, 56), badge=(100, -40)), name="card …7302")
s.part("check", "shield", at(600, 60), at(260, 265), name="Check")
s.part("log", "table", at(600, 210, value=(0, 66)), at(260, 385, value=(-100, -30), badge=(-90, 32)), name="Payment log")
s.part("bank", "key", at(400, 210), at(70, 385), name="Card's bank")
s.wire("in", "pays", "job")
s.wire("keep", "job", "now")
s.wire("read", "now", "check")
s.wire("write", "check", "log")
s.wire("dispute", "bank", "log")

step(
    "13:58, a payment on card …7302. The stream job keeps its payments of the last ten minutes: **1**.",
    s.draw(now=["in", "keep", "now"], values={"job": "13:58", "now": "1 payment"}, moves=[go("in", "keep", tag="13:58")]),
)
step(
    "14:07, another. The check reads 1 for it, the one before. The job now holds **2**.",
    s.draw(now=["in", "keep", "now"], values={"job": "13:58, 14:07", "now": "2 payments"}, moves=[go("in", "keep", tag="14:07")]),
)
step(
    "14:08: the payment of 13:58 is ten minutes old. **No event says so**: the job's own clock takes it out.",
    s.draw(now=["job", "now"], values={"job": "14:07", "now": "1 payment"}, badges={"now": "13:58 out"}),
)
step(
    "14:12, P-58213. The check reads **1**, before the job adds it, and that 1 goes to the log with it.",
    s.draw(now=["read", "write", "log"], values={"job": "14:07", "now": "1 payment", "log": "P-58213: 1"}, badges={"check": "read: 1"}, moves=[go("read", "write", tag="1")]),
)
step(
    "Weeks later the bank's dispute says fraud. Training takes the logged 1, never a count made again.",
    s.draw(now=["dispute", "log"], values={"job": "empty", "now": "no payment", "log": "1, fraud"}, badges={"log": ("label", "done")}, moves=[go("dispute", tag="fraud")]),
)
