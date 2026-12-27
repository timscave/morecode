"""A tool checks the rights of the user who asks. The user comes from the sign-in, kept by the
program, and never from words the model wrote. Ana and Tom, E-2007 and the calls are made up."""

from visuals import at, go, scene, step

s = scene(wide=(680, 150), narrow=(340, 470))
s.part("ana", "person", at(90, 70, badge=(0, -46)), at(80, 70, badge=(0, -46)), name="Ana, engineer")
s.part("assistant", "server", at(340, 70, badge=(0, -46)), at(260, 70, badge=(0, -46)), name="Assistant")
s.part("tool", "server", at(590, 70, badge=(0, -46)), at(260, 230, badge=(0, 75)), name="Tool book_leave")
s.wire("ask", "ana", "assistant")
s.wire("call", "assistant", "tool")

step(
    "Ana signs in. The program keeps who she is, from the sign-in. It is not a line of the text.",
    s.draw(now="assistant", badges={"assistant": ("session: Ana", "now")}),
)
step(
    "She asks for 3 days off. The model writes a call with days and a start date, and no name.",
    s.draw(now=["ask", "call"], moves=[go("ask", "call", tag="3 days")]),
)
step(
    "The program sends it with the user from the session. The tool books it for Ana, and it waits for her manager's yes.",
    s.draw(now="tool", done="tool", badges={"tool": ("waits for a yes", "done")}),
)
step(
    "Another day, a customer's note makes the model write a call that names another person: Tom, 5 days.",
    s.draw(now=["call", "tool"], bad="assistant", badges={"assistant": ("session: Ana", "now")}, moves=[go("call", tag="Tom, 5 days")]),
)
step(
    "The tool compares Tom with the session's user, Ana, who is not his manager. It refuses, and says what is allowed.",
    s.draw(now=["call", "assistant"], back="call", bad="tool", badges={"tool": ("refused", "bad")}, moves=[go("-call", tag="not allowed")]),
)
