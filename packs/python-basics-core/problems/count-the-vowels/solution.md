## Count as you go

Keep the count in a name that starts at 0, before the loop. The loop looks at each letter once, and adds
1 when it is a vowel. After the last letter the count is the answer.

```python
class Solution:
    def count_the_vowels(self, word: str) -> int:
        count = 0
        for letter in word:
            if letter in "aeiou":
                count += 1
        return count
```

`count += 1` is short for `count = count + 1`. The `return` stands under the `for`, not inside it: inside,
it would end the method at the first letter.
