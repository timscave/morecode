## Take it apart, turn it round, put it together

`split` cuts the sentence at its spaces and gives a list of words. `[::-1]` is that list from back to front.
`join` makes one string of a list again, with the string before the dot between every two words.

```python
class Solution:
    def reverse_the_words(self, sentence: str) -> str:
        words = sentence.split()
        return " ".join(words[::-1])
```

`sentence[::-1]` on its own would turn round every letter, and give `eerht owt eno`.
