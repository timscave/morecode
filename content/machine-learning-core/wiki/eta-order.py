"""Nora's order on Spoonrun: one time on the list and a range at checkout before she orders, then a time updated at
each event on the way. The numbers come from eta-updates.py, which works them out."""

from visuals import at, go, scene, step

PAID = 19 * 60 + 2  # 19:02, in minutes since midnight
SHOWN, LOW, HIGH = 27, 17, 31  # the list's time and the range at checkout, rounded from 26.9, 17.3 and 31.3
READY, AT_READY, PICKED, AT_PICKUP, ARRIVED = 15, 28, 17, 25, 24.6  # minutes since paying


def clock(minutes):
    t = PAID + round(minutes)
    return f"{t // 60}:{t % 60:02d}"


assert (clock(SHOWN), clock(LOW), clock(HIGH)) == ("19:29", "19:19", "19:33")
assert (clock(READY), clock(AT_READY), clock(PICKED), clock(AT_PICKUP), clock(ARRIVED)) == ("19:17", "19:30", "19:19", "19:27", "19:27")
assert READY - 12 == 3  # 12 minutes is this kitchen's usual at dinner

s = scene(wide=(690, 270), narrow=(340, 440))
s.part("nora", "phone", at(60, 130, badge=(0, -50)), at(70, 60, badge=(0, -48)), name="Nora")
s.part("app", "server", at(260, 130, badge=(0, -50)), at(250, 60, badge=(0, -48)), name="Spoonrun")
s.part("kitchen", "person", at(470, 60), at(70, 230), name="Lido Pizza")
s.part("courier", "person", at(470, 210), at(250, 230), name="Courier")
s.part("clock", "clock", at(630, 130, value=(0, 46)), at(160, 370, value=(0, 46)))
s.wire("ask", "nora", "app")
s.wire("ready", "kitchen", "app", points=[(445, 60), (360, 60), (360, 120), (294, 120)], narrow={"points": [(70, 192), (70, 160), (230, 160), (230, 120)]})
s.wire("ride", "courier", "app", points=[(445, 210), (360, 210), (360, 140), (294, 140)], narrow={"points": [(250, 192), (250, 118)]})


def show(say, time, **drawn):
    step(say, s.draw(values={"clock": time}, **drawn))


show("Friday, 19:02. On the list, Lido Pizza says **27 min**: a time from what is known before any order.", "19:02", now=["ask", "app"], badges={"nora": "27 min"}, moves=[go("ask", tag="list")])
show("At checkout: **17 to 31 min**, 19:19 to 19:33. Nora pays, and the clock of the label starts.", "19:02", now=["ask", "nora", "app"], badges={"nora": "17–31 min", "app": "paid"}, moves=[go("ask", tag="pay")])
show("19:17: the pizza is ready, 3 minutes later than this kitchen's usual. The app now says **19:30**.", "19:17", now=["ready", "app"], badges={"nora": "19:30", "app": "ready"}, moves=[go("ready", tag="ready")])
show("19:19: the courier picks it up, with 2 km of road left. The app says **19:27**.", "19:19", now=["ride", "app"], badges={"nora": "19:27", "app": "on the road"}, moves=[go("ride", tag="picked up")])
show("19:27: delivered, 25 minutes after paying: the label. Inside the range, and before the list's 27.", "19:27", now=["ride", "nora"], badges={"nora": ("delivered", "done"), "app": ("label: 25", "done")}, moves=[go("ride", tag="delivered")])
