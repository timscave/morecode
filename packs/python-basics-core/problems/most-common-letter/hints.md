## Hint 1

Count into a dictionary: `counts[letter] = counts.get(letter, 0) + 1`. Then go over `counts.items()` and
keep the letter with the highest count so far.
