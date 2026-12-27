"""The whole design of Pebblepost's moderation: lists and rules, a model with a head for each harm, a queue ordered by
expected harm, reviewers, and labels from reviews and from a random sample of views that train the next model."""

from visuals import at, column, scene, still

s = scene(wide=(690, 300), narrow=(340, 480))
s.part("posts", "phone", at(50, 60), at(70, 40), name="Posts")
s.part("lists", "shield", at(240, 60), at(260, 40), name="Lists, rules")
s.part("model", "server", at(430, 60), at(260, 160), name="Model")
s.part("queue", "queue", at(620, 60), at(260, 280), name="Queue")
s.part("views", "table", at(240, 210), at(70, 280), name="Random views")
s.part("labels", "file", at(430, 210), at(70, 160), name="Labels")
s.part("people", "person", at(620, 210), at(260, 400), name="Reviewers")
s.wire("post", "posts", "lists")
s.wire("then", "lists", "model", narrow={})
s.wire("wait", "model", "queue", narrow={})
s.wire("review", "queue", "people", narrow={})
s.wire("label", "people", "labels", narrow={"points": [(226, 400), (160, 400), (160, 172), (104, 172)]})
s.wire("sample", "views", "labels", narrow={})
s.wire("train", "labels", "model", narrow={})
still(
    "Lists and rules first, then a chance for each harm; people decide the middle, and labels train the model.",
    column(s.draw(now=["post", "then", "wait"])),
)
