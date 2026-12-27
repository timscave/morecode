"""Trim, lower and split_part on three addresses."""

from visuals import records, step

RAW = ["rosa@mail.test", " ROSA@mail.test ", "bram@post.test"]
trimmed = [text.strip() for text in RAW]
small = [text.lower() for text in trimmed]
domains = [text.split("@")[1] for text in small]
assert small[0] == small[1] and domains == ["mail.test", "mail.test", "post.test"]


def table(texts, cut=False, **marks):
    shown = [text.replace(" ", "␣") for text in texts]
    return records(["email", "domain"], [[text, domains[n] if cut else ""] for n, text in enumerate(shown)], **marks)


step("Two of these are the same address. `␣` is a space. For the database they are three texts.", table(RAW, bad=1))
step("`trim` takes the spaces off both ends.", table(trimmed, focus="email", now=1))
step("`lower` makes all letters small. Now the first two are equal.", table(small, focus="email", now=[0, 1]))
step("`split_part(…, '@', 2)` gives the part after the `@`.", table(small, True, focus="domain", now=range(3)))
step("Group by it: 2 for mail.test and 1 for post.test.", table(small, True, focus="domain", done=range(3)))
