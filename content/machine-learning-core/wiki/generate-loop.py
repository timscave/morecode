"""Writing one token at a time: the model gives every token of its 32,000 a share, one is picked
(here the likeliest), it is appended to the text, and the model reads the longer text again. The
answer and its shares are made up, written for the picture; a real model gives its own."""

from visuals import column, records, step

QUESTION = "My basil went black after a frost. What now?"
STEPS = [  # the text so far, then the four likeliest next tokens and their shares, made up
    ("", [("Cut", 38), ("Move", 27), ("Sorry", 12), ("Frost", 8)]),
    ("Cut", [("␣off", 46), ("␣the", 30), ("␣back", 14), ("␣it", 4)]),
    ("Cut off", [("␣the", 71), ("␣black", 18), ("␣any", 6), ("␣all", 3)]),
    ("Cut off the", [("␣black", 52), ("␣dead", 30), ("␣leaves", 10), ("␣soft", 5)]),
    ("Cut off the black leaves.", [("end", 64), ("␣Then", 20), ("␣Keep", 9), ("␣Move", 4)]),
]


def rows(shares):
    others = 100 - sum(share for _, share in shares)
    assert others >= 0
    return [[token, f"{share}%"] for token, share in shares] + [["31,996 others", f"{others}%"]]


def picked(shares):
    return max(range(len(shares)), key=lambda i: shares[i][1])


pictures = [records(["next token", "share"], rows(shares), focus="share", now=picked(shares)) for _, shares in STEPS]
assert all(picked(shares) == 0 for _, shares in STEPS)  # the likeliest is listed first

step(f"“{QUESTION}” The model gives each of its 32,000 tokens a share: Cut 38%. It picks Cut.", pictures[0])
step("“Cut” is appended, and the model reads the longer text: ␣off gets 46%, and is picked.", pictures[1])
step("Again with “Cut off”: ␣the, 71%. Each new token is read with all the text before it.", pictures[2])
step("“Cut off the”: ␣black, 52%. Two more rounds write ␣leaves and the full stop.", pictures[3])
step("After “Cut off the black leaves.” the end token wins, with 64%, and the answer stops. Made-up shares.", pictures[4])
