"""A renter taps Book. The check asks the model and waits until 40 ms after the request arrived; when it is
late, a simple rule answers, so that the request is answered within 50 ms."""

from visuals import at, go, scene, step

DEADLINE, RULE_MS, RULES_MS, BUDGET = 40, 1, 3, 50  # RULES_MS: the usual time of the rules that follow
TYPICAL = 29  # serve-time: 4 + 8 + 14 + 3
assert DEADLINE + RULE_MS + RULES_MS <= BUDGET

s = scene(wide=(680, 270), narrow=(340, 430))
s.part("renter", "phone", at(60, 135), at(60, 50), name="Renter")
s.part("check", "shield", at(270, 135, badge=(0, -46)), at(190, 150, badge=(0, -46)), name="Rental check")
s.part("model", "server", at(600, 60, badge=(0, -46)), at(190, 290, badge=(80, -30)), name="Model")
s.part("rule", "table", at(600, 210, badge=(0, -46)), at(60, 290, badge=(0, 92)), name="Simple rule")
s.wire("tap", "renter", "check", narrow={"leave": "bottom", "enter": "left"})
s.wire("ask", "check", "model", shift=(-14, 0), bend=420)
s.wire("fall", "check", "rule", shift=(14, 0), bend=420, narrow={"shift": (-25, 0)})

step(
    "A renter taps Book. The rental check asks the model, and waits until **40 ms**, counted from the tap.",
    s.draw(now=["tap", "check", "ask"], moves=[go("tap", tag="Book"), go("ask")], badges={"check": "clock: 0 ms"}),
)
step(
    "Usually the model answers in time, and the check approves: a typical request takes 29 ms in all.",
    s.draw(now=["ask", "model"], done=["check"], moves=[go("-ask", tag="yes")], badges={"check": (f"approved, {TYPICAL} ms", "done"), "model": "answered"}),
)
step(
    "Another request: the model is busy and has said nothing at **40 ms**. The check stops waiting.",
    s.draw(bad=["model"], now=["check"], badges={"check": f"clock: {DEADLINE} ms", "model": ("no answer", "bad")}),
)
step(
    "The check asks a rule: a new renter asking for a tool over €400? No. It takes 1 ms.",
    s.draw(now=["fall", "rule"], moves=[go("fall", tag="rule")], badges={"check": f"clock: {DEADLINE + RULE_MS} ms", "rule": "1 ms"}),
)
step(
    "Approved, with the rules after it, at about 44 ms and within the 50. Each fallback is counted: about 1 request in 100.",
    s.draw(done=["check"], badges={"check": (f"approved, {DEADLINE + RULE_MS + RULES_MS} ms", "done"), "rule": "fallback +1"}),
)
