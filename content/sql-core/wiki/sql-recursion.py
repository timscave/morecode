"""A recursive query round by round: who came through Nour."""

from visuals import graph, step

INVITED = {"Ivo": "Nour", "Mei": "Nour", "Lena": "Ivo", "Ines": "Lena"}
tree = graph(
    {"Nour": (3, 0), "Ivo": (2, 1), "Mei": (4, 1), "Lena": (2, 2), "Ines": (2, 3)},
    [(host, guest) for guest, host in INVITED.items()],
)
found, last, rounds = [], ["Nour"], []
while last:
    rounds.append(last)
    found += last
    last = [guest for guest, host in INVITED.items() if host in last]
assert rounds == [["Nour"], ["Ivo", "Mei"], ["Lena"], ["Ines"]]

SAY = [
    "The first half gives the start: Nour, with 0 steps.",
    "Round 1 reads that one row. Who was invited by Nour? Ivo and Mei, with 1 step.",
    "Round 2 reads only the rows of round 1. Ivo invited Lena, and Mei nobody. 2 steps.",
    "Round 3 reads Lena alone, and finds Ines. 3 steps.",
]
done = []
for say, now in zip(SAY, rounds, strict=True):
    step(say, tree.draw(now=now, done=done))
    done = done + now
step("Round 4 reads Ines, who invited nobody. No new row, so it stops: the result is all five.", tree.draw(done=done))
