"""An action that can't be taken back: an order that times out and is sent again, and one over
€250 that waits for a manager. The key and the prices are assumptions of the lesson: TW-30418 is
€38, the Aurora 7's fan motor TW-41007 is €310."""

from visuals import at, go, scene, step

SENSOR, MOTOR, LIMIT = 38, 310, 250
assert 2 * SENSOR == 76 and SENSOR <= LIMIT < MOTOR

s = scene(wide=(680, 260), narrow=(340, 470))
s.part("program", "server", at(100, 70, badge=(0, -46)), at(90, 70, badge=(0, -46)), name="Tidewell's program")
s.part("orders", "database", at(590, 70, badge=(0, -46), value=(-100, 50)), at(260, 70, badge=(0, -46), value=(0, 72)), name="Order system")
s.part("manager", "person", at(330, 200, badge=(0, -46)), at(80, 330, badge=(95, -10)), name="Manager")
s.wire("order", "program", "orders")
s.wire("ask", "program", "manager", leave="bottom", enter="left")

step(
    "The program sends the order for TW-30418, €38, with a key it made for this one order: `K1`.",
    s.draw(now=["order", "orders"], values={"orders": "0 orders"}, moves=[go("order", tag="TW-30418, K1")]),
)
step(
    "The order is placed, but the reply is lost. The program sees a timeout and can't tell.",
    s.draw(now="orders", badges={"program": ("timeout", "bad")}, values={"orders": "1 order"}),
)
step(
    "Without a key, the retry would be a new order: 2 sensors, €76, where one was wanted.",
    s.draw(now=["order", "orders"], bad="orders", values={"orders": ("2 orders", "bad")}, moves=[go("order", tag="TW-30418")]),
)
step(
    "With the key, the retry is recognised: the system does nothing and answers “already ordered”. Still 1 order.",
    s.draw(now=["order", "orders"], done="orders", values={"orders": ("1 order", "done")}, moves=[go("order", tag="TW-30418, K1")]),
)
step(
    "The Aurora 7's fan motor TW-41007 costs €310, over €250. Before it is ordered, a manager is asked.",
    s.draw(now=["ask", "manager"], badges={"manager": "reads the action"}, values={"orders": "1 order"}, moves=[go("ask", tag="TW-41007, €310")]),
)
step(
    "The manager sees what will happen, from the tool: 1 × TW-41007, €310, job J-5210. They say yes.",
    s.draw(now="manager", badges={"manager": ("yes", "done")}, values={"orders": "1 order"}),
)
step(
    "Only then is the motor ordered, and the order system holds both orders.",
    s.draw(now=["order", "orders"], done="orders", values={"orders": ("2 orders", "done")}, moves=[go("order", tag="TW-41007, yes")]),
)
