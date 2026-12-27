"""Eight logged requests of the rental check, replayed through the training job's code and through the
server's: the rows where the two numbers differ are found, and they share a cause."""

from visuals import records, step

# Days late of the rentals each request's renter had; 0 is a tool that came back on time (an empty value).
LOGGED = [
    ("#4801", [0, 0, 3, 0, 2]),
    ("#4802", [0, 0, 0, 0]),
    ("#4803", [1, 0, 0, 1]),
    ("#4804", [2, 2, 2]),
    ("#4805", [0, 0, 0, 4]),
    ("#4806", [0, 0, 0]),
    ("#4807", [3, 3]),
    ("#4808", [0, 0]),
]


def training_job(days):
    return sum(days) / len(days)


def server_query(days):
    late = [d for d in days if d > 0]
    return sum(late) / len(late) if late else 0.0


train = [training_job(d) for _, d in LOGGED]
serve = [server_query(d) for _, d in LOGGED]
DIFFER = [i for i in range(len(LOGGED)) if abs(train[i] - serve[i]) > 1e-9]
assert DIFFER == [0, 2, 4] and (train[0], serve[0]) == (1.0, 2.5)
# They differ exactly where a renter has late returns and on-time ones: all late, or none late, agree.
for (_, days), t, s in zip(LOGGED, train, serve):
    mixed = any(d > 0 for d in days) and any(d == 0 for d in days)
    assert (abs(t - s) > 1e-9) == mixed


def table(trained=False, served=False, now=None, focus="request"):
    rows = []
    for i, (name, days) in enumerate(LOGGED):
        shown = " ".join("-" if d == 0 else str(d) for d in days)
        rows.append([name, shown, f"{train[i]:.1f}" if trained else "", f"{serve[i]:.1f}" if served else ""])
    return records(["request", "days late", "train", "server"], rows, focus=focus, now=now)


step(
    "8 of today's requests, with the rentals the server read for each. A dash is a tool that came back on time.",
    table(),
)
step("The training job's code works out its number for each of them.", table(trained=True, focus="train"))
step("The server's code works out its number for the same 8.", table(trained=True, served=True, focus="server"))
step(f"Compare them: **{len(DIFFER)} of 8** differ, requests #4801, #4803 and #4805.", table(trained=True, served=True, now=DIFFER, focus="server"))
step(
    "Each has late and on-time returns. The 5 others have only one kind, where skipping empty values changes nothing.",
    table(trained=True, served=True, now=DIFFER, focus="days late"),
)
