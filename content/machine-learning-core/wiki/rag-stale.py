"""The leave policy changed yesterday and the index didn't: a nightly job that only adds documents
it has never seen, the answer that follows, and the fix."""

from visuals import at, go, scene, step

s = scene(wide=(680, 270), narrow=(340, 440))
s.part("hr", "person", at(60, 70, badge=(0, -46)), at(60, 60, badge=(0, -46)), name="HR")
s.part("store", "file", at(330, 70, badge=(0, -46)), at(250, 60, badge=(0, -46)), name="Document store")
s.part("job", "clock", at(600, 70, badge=(0, -46)), at(250, 200, badge=(-100, 0)), name="Index job")
s.part("index", "database", at(600, 210, badge=(-100, -30), value=(-100, 30)), at(250, 340, badge=(-100, -40), value=(0, 72)), name="Search index")
s.part("assistant", "server", at(330, 210, badge=(0, -46)), at(60, 340, badge=(0, 72)), name="Assistant")
s.part("engineer", "phone", at(60, 210, badge=(0, -46)), at(60, 200, badge=(0, -46)), name="Engineer")
s.wire("edit", "hr", "store")
s.wire("read", "store", "job")
s.wire("write", "job", "index")
s.wire("search", "assistant", "index")
s.wire("ask", "engineer", "assistant")

step(
    "Monday 14 December, 16:00: HR raises the leave carried over from 5 days to 8: version 7.",
    s.draw(now=["edit", "store"], badges={"store": "policy v7"}, values={"index": "policy v6"}, moves=[go("edit", tag="8 days")]),
)
step(
    "02:00: the index job adds only documents it has never seen. The policy isn't new: skipped.",
    s.draw(now=["read", "job"], badges={"job": "0 new"}, values={"index": "policy v6"}, moves=[go("read", tag="new?")]),
)
step(
    "Tuesday 09:00: an engineer asks. The index holds version 6, and the answer says 5 days.",
    s.draw(now=["ask", "search"], bad="index", badges={"assistant": ("5 days [v6]", "bad")}, values={"index": "policy v6"}, moves=[go("ask", "search", tag="carry over?")]),
)
step(
    "The fix: the store sends an event on every change, and the job replaces that document's chunks.",
    s.draw(now=["read", "write"], badges={"job": "changed"}, values={"index": "policy v7"}, moves=[go("read", "write", tag="v7")]),
)
step(
    "Asked again, the answer says 8 days and cites version 7 of 14 December, so its age shows.",
    s.draw(now=["ask", "search"], done="index", badges={"assistant": ("8 days [v7]", "done")}, values={"index": "policy v7"}, moves=[go("ask", "search", tag="carry over?")]),
)
