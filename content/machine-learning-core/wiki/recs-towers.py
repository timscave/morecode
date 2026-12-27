"""The two towers: one turns what is known of the user into a vector of 64 numbers when the page is asked for, the
other each video into a vector of 64 ahead of time. The score of a video is the dot product of the two."""

from visuals import at, column, scene, still

VIDEOS, NUMBERS, BYTES = 20_000_000, 64, 4
assert VIDEOS * NUMBERS * BYTES == 5_120_000_000  # 5.12 GB for all the video vectors at 32 bits

s = scene(wide=(690, 290), narrow=(340, 475))
s.part("user", "person", at(60, 70), at(80, 50), name="Dalia now")
s.part("utower", "server", at(220, 70), at(80, 170), name="User tower", note="64 numbers")
s.part("video", "file", at(60, 210), at(260, 50), name="Each video")
s.part("vtower", "server", at(220, 210), at(260, 170), name="Video tower", note="64 numbers")
s.part("index", "database", at(420, 210), at(260, 310), name="Vector index", note="20M × 64")
s.part("top", "block", at(600, 210, size=(120, 56)), at(80, 440, size=(130, 50)), name="400 nearest")
s.wire("u", "user", "utower")
s.wire("v", "video", "vtower")
s.wire("store", "vtower", "index")
s.wire("ask", "utower", "index", points=[(252, 70), (420, 70), (420, 173)], narrow={"points": [(80, 245), (80, 310), (228, 310)]})
s.wire("found", "index", "top")
still(
    "The user tower runs at 20:14; the video tower ran ahead for 20 million. Score: the dot product.",
    column(s.draw(now=["ask", "found", "top"], values={"top": "of 20 million"})),
)
