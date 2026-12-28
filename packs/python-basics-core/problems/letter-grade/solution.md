## From the top down

Python stops at the first test that is true. So `score >= 80` is only tried when the score is below 90,
and you do not have to write that part.

```python
class Solution:
    def letter_grade(self, score: int) -> str:
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        else:
            return "F"
```

The order matters: with `score >= 70` first, a score of 95 would get a C.
