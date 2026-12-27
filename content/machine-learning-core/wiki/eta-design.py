"""The whole design of Spoonrun's estimates: a promise model for the list and checkout, update models fed by the
order's events, and labels from delivered orders that train both again each week."""

from visuals import at, column, scene, still

s = scene(wide=(690, 300), narrow=(340, 480))
s.part("people", "phone", at(50, 70), at(70, 40), name="Customers")
s.part("promise", "server", at(260, 70), at(260, 40), name="Promise model")
s.part("features", "block", at(470, 70, size=(140, 56)), at(260, 160, size=(130, 56)), name="Features")
s.part("train", "file", at(640, 70), at(70, 160), name="Training")
s.part("update", "server", at(260, 220), at(70, 280), name="Update models")
s.part("events", "queue", at(470, 220), at(260, 280), name="Order events")
s.part("kitchens", "person", at(615, 220), at(260, 400), name="Kitchens, couriers")
s.wire("list", "people", "promise")
s.wire("read", "features", "promise", narrow={})
s.wire("happen", "kitchens", "events", narrow={})
s.wire("push", "events", "update")
s.wire("tell", "update", "people", points=[(226, 220), (50, 220), (50, 128)], narrow={"points": [(36, 280), (16, 280), (16, 40), (45, 40)]})
s.wire("label", "events", "train", points=[(470, 196), (470, 160), (640, 160), (640, 128)], narrow={"points": [(260, 256), (260, 232), (70, 232), (70, 218)]})
s.wire("ship", "train", "promise", points=[(640, 34), (640, 16), (260, 16), (260, 30)], narrow={"points": [(98, 160), (180, 160), (180, 60), (226, 60)]})
still(
    "A promise before the order, an update after each event, and delivered orders that train both.",
    column(s.draw(now=["list", "read", "push", "tell"], values={"features": "queue, rain, …"})),
)
