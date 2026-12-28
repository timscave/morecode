## Two positions

Positions start at `0`, so the first letter is `word[0]`. A negative position counts from the end, so
the last letter is `word[-1]`, however long the word is.

```python
class Solution:
    def first_and_last_letter(self, word: str) -> str:
        return word[0] + word[-1]
```

A word of one letter needs nothing special: both positions are the same letter.
