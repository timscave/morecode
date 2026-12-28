## Repeat while it is above 1

A `while` loop runs as long as its test is true. Each time round, halve the number and count one more.

```python
class Solution:
    def how_many_halvings(self, n: int) -> int:
        count = 0
        while n > 1:
            n = n // 2
            count += 1
        return count
```

The test comes first, so for `n = 1` the loop never runs and the count stays 0. Even for a thousand million
the loop runs only 29 times: halving is that quick, and it is why
[binary search](wiki:binary-search) is too.
