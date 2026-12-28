## Count, then find the largest

The first loop fills the dictionary: `get(letter, 0)` is the count so far, or 0 for a letter that is new. The
second loop goes over the letters with their counts, and remembers the best one it has seen.

```python
class Solution:
    def most_common_letter(self, word: str) -> str:
        counts = {}
        for letter in word:
            counts[letter] = counts.get(letter, 0) + 1

        best = ""
        most = 0
        for letter, count in counts.items():
            if count > most:
                best = letter
                most = count
        return best
```

Later you will write the same with [`Counter`](wiki:python-useful-functions#counter): the answer is
`Counter(word).most_common(1)[0][0]`.
