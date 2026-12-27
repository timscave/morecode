"""The whole design of Kettlebay's assistant: the program around the model reads the help index and the customer's
own orders, a refund program decides by rules, a queue hands over to people, and a log feeds the weekly reading."""

from visuals import at, column, scene, still

s = scene(wide=(690, 300), narrow=(340, 480))
s.part("customer", "phone", at(50, 60), at(70, 40), name="Customer")
s.part("bot", "server", at(240, 60), at(260, 40), name="Assistant")
s.part("help", "database", at(430, 60), at(260, 160), name="Help index")
s.part("log", "table", at(620, 60), at(260, 280), name="Log")
s.part("refund", "shield", at(70, 210), at(70, 160), name="Refund program")
s.part("orders", "database", at(240, 210), at(70, 280), name="Orders")
s.part("queue", "queue", at(430, 210), at(70, 400), name="Hand-over queue")
s.part("people", "person", at(620, 210), at(260, 400), name="People")
s.wire("ask", "customer", "bot")
s.wire("search", "bot", "help", narrow={})
s.wire("write", "bot", "log", points=[(240, 20), (240, 10), (620, 10), (620, 28)], narrow={"points": [(294, 40), (322, 40), (322, 280), (300, 280)]})
s.wire("read", "bot", "orders", points=[(240, 118), (240, 171)], narrow={"points": [(220, 98), (220, 110), (190, 110), (190, 280), (104, 280)]})
s.wire("request", "bot", "refund", points=[(220, 118), (220, 140), (70, 140), (70, 171)], narrow={"points": [(226, 60), (160, 60), (160, 160), (102, 160)]})
s.wire("hand", "bot", "queue", points=[(260, 118), (260, 140), (430, 140), (430, 186)], narrow={"points": [(294, 60), (312, 60), (312, 350), (70, 350), (70, 376)]})
s.wire("take", "queue", "people", narrow={})
still(
    "The signed-in customer's orders, refunds by rules, hand-overs by a queue, every turn logged.",
    column(s.draw(now=["ask", "search", "read"])),
)
